"""DSnakes account session for DsnakesOS.

The refresh token (the long-lived one) lives in the desktop's password store
(KWallet, through the standard Secret Service API). The short-lived access
token only ever sits in $XDG_RUNTIME_DIR, which is memory-backed and private.
The password is never stored.
"""
import contextlib
import fcntl
import io
import json
import os
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
import uuid

API = os.environ.get("DSNAKES_API", "https://games.dsnakes.com/api/v1")
SOCIAL = os.environ.get("DSNAKES_SOCIAL_API", "https://social.dsnakes.com/api/v1")
USER_AGENT = "DsnakesOS/0.2"
SECRET = ["service", "dsnakes-network", "kind", "refresh-token"]
ACCESS_LIFETIME = 3 * 3600  # the server issues 4 h tokens; renew well before that
CONFIG = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "dsnakesos")


class ApiError(Exception):
    def __init__(self, message, status=0):
        super().__init__(message)
        self.status = status


class SignedOut(Exception):
    """No DSnakes account on this PC, or the session has ended."""


def _runtime(name):
    return os.path.join(os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}", name)


def _write_private(path, text):
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path))  # created 0600
    with os.fdopen(fd, "wb" if isinstance(text, bytes) else "w") as f:
        f.write(text)
    os.replace(tmp, path)


def _device_id():
    path = os.path.join(CONFIG, "device-id")
    try:
        with open(path) as f:
            value = f.read().strip()
        if value:
            return value
    except FileNotFoundError:
        pass
    value = str(uuid.uuid4())
    _write_private(path, value)
    return value


class _Sending(io.BytesIO):
    """Tells how much has gone out."""
    def __init__(self, data, told):
        super().__init__(data)
        self.size, self.told = len(data), told

    def read(self, _n=-1):
        part = super().read(262144)
        self.told(self.tell() / self.size)
        return part


def request(method, path, body=None, token=None, api=None, upload=None):
    """`upload` is (file name, type, bytes), sent the way a web form does; a
    fourth one is called with how much has gone out, from 0 to 1."""
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json", "X-Device-Id": _device_id()}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    elif upload:
        name, kind, content, *told = upload
        edge = uuid.uuid4().hex
        safe = "".join(c for c in name if c.isalnum() or c in "._-") or "file"
        data = (f'--{edge}\r\nContent-Disposition: form-data; name="file"; filename="{safe}"\r\nContent-Type: {kind}\r\n\r\n'.encode()
                + content + f"\r\n--{edge}--\r\n".encode())
        headers["Content-Type"] = f"multipart/form-data; boundary={edge}"
        if told:
            headers["Content-Length"] = str(len(data))
            data = _Sending(data, told[0])
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request((api or API) + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=180 if upload and len(upload) > 3 else 60 if upload else 15) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        try:
            message = json.load(e).get("error")
        except (ValueError, AttributeError):
            message = None
        raise ApiError(message or f"The DSnakes server answered with error {e.code}.", e.code) from None
    except (OSError, ValueError):
        raise ApiError("Can't reach the DSnakes Network. Check your internet connection.") from None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def download(url, limit):
    """A picture from our own sites, or nothing. Never follows a link elsewhere."""
    try:
        with urllib.request.build_opener(_NoRedirect).open(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=15) as resp:
            data = resp.read(limit + 1)
    except (OSError, ValueError):
        return b""
    return data if len(data) <= limit else b""


# --- password store ---------------------------------------------------------

def _load_refresh():
    out = subprocess.run(["secret-tool", "lookup", *SECRET], capture_output=True, text=True, check=False)
    return out.stdout.strip() if out.returncode == 0 else ""


def _save_refresh(token):
    out = subprocess.run(["secret-tool", "store", "--label=DSnakes account", *SECRET],
                         input=token, text=True, capture_output=True, check=False)
    if out.returncode != 0:
        raise ApiError("Your password store (KWallet) is locked or unavailable, so the sign-in can't be saved.")


def _clear():
    subprocess.run(["secret-tool", "clear", *SECRET], capture_output=True, check=False)
    with contextlib.suppress(FileNotFoundError):
        os.unlink(_runtime("dsnakes-access"))


@contextlib.contextmanager
def _lock():
    # Refresh tokens are single use: two processes renewing at once would
    # throw away each other's session.
    with open(_runtime("dsnakes-account.lock"), "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


# --- session ----------------------------------------------------------------

def _store(data):
    _save_refresh(data["refreshToken"])
    _write_private(_runtime("dsnakes-access"), data["accessToken"])


def login(email, password):
    """Returns None when signed in, or the 2FA challenge to pass to verify()."""
    data = request("POST", "/auth/login", {"email": email, "password": password})
    if data.get("twoFactorRequired"):
        return data
    with _lock():
        _store(data)
    return None


def verify(challenge, code):
    data = request("POST", "/auth/2fa/verify", {"pendingToken": challenge["pendingToken"], "code": code})
    with _lock():
        _store(data)


def access_token(force=False):
    path = _runtime("dsnakes-access")
    with _lock():
        if not force:
            with contextlib.suppress(FileNotFoundError):
                if time.time() - os.path.getmtime(path) < ACCESS_LIFETIME:
                    with open(path) as f:
                        return f.read().strip()
        refresh = _load_refresh()
        if not refresh:
            raise SignedOut
        try:
            data = request("POST", "/auth/refresh", {"refreshToken": refresh})
        except ApiError as e:
            if e.status == 401:  # really expired or revoked, unlike a network hiccup
                _clear()
                raise SignedOut from None
            raise
        _store(data)
        return data["accessToken"]


def call(method, path, body=None, api=None, upload=None):
    """A request as the signed-in user; renews the session when needed."""
    try:
        return request(method, path, body, access_token(), api, upload)
    except ApiError as e:
        if e.status != 401:
            raise
    return request(method, path, body, access_token(force=True), api, upload)


def get(path, api=None):
    return call("GET", path, api=api)


def logout():
    with _lock():
        refresh = _load_refresh()
        if refresh:
            with contextlib.suppress(ApiError):  # offline: still sign out here
                request("POST", "/auth/logout", {"refreshToken": refresh})
        _clear()
