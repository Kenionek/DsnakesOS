"""What the desktop shows from the DSnakes Network: your profile, friends,
messages, TeamSpeak, sharing a picture, and your look on every PC."""
import contextlib
import glob
import hashlib
import json
import os
import re
import subprocess
from datetime import timezone
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlencode, urljoin, urlsplit

import dsnakes_account as account
from dsnakes_account import ApiError

CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "dsnakesos")
PROFILE = os.path.join(CACHE, "profile.json")
LOOK = os.path.join(account.CONFIG, "look.json")
REMINDED = os.path.join(CACHE, "streak-reminder")  # the day of the last one
NO_REMINDER = os.path.join(account.CONFIG, "no-streak-reminder")
SYNC = os.path.join(account.CONFIG, "sync-look")
KINDS = ("theme", "live", "wallpaper", "accent", "taskbar", "size", "today")  # the order they go on: each may undo a later one
REACTIONS = ("like", "love", "laugh", "wow", "sad", "fire", "thanks", "snake")  # as on Social; the drawings are in control/reactions
MAX_PICTURE = 5 * 1024 * 1024  # the server's limit


def social(path):
    return account.get(path, api=account.SOCIAL)


def picture(url, base):
    """Pictures only ever come from DSnakes itself."""
    full = urljoin(base, str(url or ""))
    try:
        parts = urlsplit(full)
        host = parts.hostname or ""
    except ValueError:
        return ""
    same = parts.netloc == urlsplit(base).netloc
    return full if url and (same or parts.scheme == "https" and (host == "dsnakes.com" or host.endswith(".dsnakes.com"))) else ""


def own_copy(url):
    """Your picture as a file on this PC. Start runs inside the desktop, which
    can't tell our sites who is asking, and this way it also shows offline."""
    path = os.path.join(CACHE, "picture-" + hashlib.sha256(url.encode()).hexdigest()[:16])
    if url and not os.path.exists(path):
        data = account.download(url, MAX_PICTURE)
        if not data.startswith((b"\x89PNG", b"\xff\xd8\xff", b"GIF8")) and data[8:12] != b"WEBP":
            return ""
        account._write_private(path, data)
    for old in glob.glob(os.path.join(CACHE, "picture-*")):
        if old != path or not url:
            os.unlink(old)
    return "file://" + path if url else ""


# --- your profile, for the Start menu ----------------------------------------

def refresh_profile():
    me = account.get("/auth/me")
    data = {"id": str(me["id"]), "name": str(me.get("displayName") or me.get("username") or ""), "username": str(me.get("username") or ""),
            "level": int(me.get("level") or 1), "xp": int(me.get("totalXp") or 0), "picture": own_copy(picture(me.get("avatarUrl"), account.API))}
    try:  # your DSnakes Daily streak; the rest doesn't need it
        daily = account.get("/daily-puzzle/status")
        data.update(streak=int(daily.get("streak") or 0), played=bool(daily.get("completedToday")))
    except (ApiError, TypeError, ValueError, AttributeError):
        pass
    account._write_private(PROFILE, json.dumps(data))
    return data


def profile():
    try:
        with open(PROFILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def forget():
    for path in (PROFILE, SYNC, REMINDED, *glob.glob(os.path.join(CACHE, "picture-*"))):
        with contextlib.suppress(FileNotFoundError):
            os.unlink(path)


# --- friends and messages ----------------------------------------------------

def chats():
    out = []
    for c in social("/chats").get("chats") or []:
        other = c.get("other") or {}
        out.append({"id": int(c["id"]), "name": str((c.get("name") if c.get("is_group") else other.get("display_name")) or "Chat"),
                    "picture": picture(c.get("photo_url") if c.get("is_group") else other.get("avatar_url"), account.SOCIAL if c.get("is_group") else account.API),
                    "last": str(c.get("last_message") or ""), "media": str(c.get("last_media") or ""), "muted": bool(c.get("muted")), "group": bool(c.get("is_group")), "unread": int(c.get("unread_count") or 0), "request": bool(c.get("is_request"))})
    return out


def messages(chat):
    me = profile().get("id")
    out = []
    for m in social(f"/chats/{int(chat)}/messages").get("messages") or []:
        media = picture(m.get("media_url"), account.SOCIAL)
        path = urlsplit(media).path
        kind = "voice" if re.search(r"/uploads/voice/[\w-]+\.m4a$", path) else "photo" if re.search(r"/uploads/chat/[\w-]+\.(png|jpe?g|webp|gif)$", path) else ""
        text = m.get("body") or ("Message deleted" if m.get("deleted") else "Call" if m.get("type") == "call" else "" if kind else "Picture or video. Open it in the browser" if m.get("media_url") else "")
        given = [{"name": r["reaction"], "count": len(r.get("uuids") or []), "mine": me in map(str, r.get("uuids") or []), "who": ", ".join(map(str, r.get("names") or []))}
                 for r in m.get("reactions") or [] if r.get("reaction") in REACTIONS]
        out.append({"id": int(m["id"]), "mine": str(m.get("sender_uuid")) == me, "name": str(m.get("sender_name") or ""), "text": str(text), "plain": bool(m.get("body")),
                    "kind": kind, "media": media if kind else "", "seconds": int(m.get("media_seconds") or 0), "reactions": given,
                    "open": not m.get("deleted") and m.get("type") != "call"})
    return out


def react(chat, message, reaction):
    """One reaction per person; None takes it back."""
    return account.call("PUT", f"/chats/{int(chat)}/messages/{int(message)}/reaction", {"reaction": reaction}, account.SOCIAL)


def send(chat, text):
    return account.call("POST", f"/chats/{int(chat)}/messages", {"body": text}, account.SOCIAL)


def mark_read(chat):
    return account.call("PATCH", f"/chats/{int(chat)}/read", {}, account.SOCIAL)


def person(row):
    return {"id": int(row.get("id") or 0), "name": str(row.get("display_name") or row.get("username") or ""), "username": str(row.get("username") or ""),
            "picture": picture(row.get("avatar_url"), account.API), "status": str(row.get("custom_status") or "")}


def friends():
    return [person(f) for f in social("/friends").get("friends") or []]


def requests():
    return [person(f) for f in social("/friends/requests").get("requests") or []]


def answer(request, yes):
    return account.call("POST", f"/friends/requests/{int(request)}/{'accept' if yes else 'decline'}", {}, account.SOCIAL)


def teamspeak():
    s = social("/teamspeak/status")
    host, port = str(s.get("host") or ""), int(s.get("voicePort") or 9987)
    good = re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]{0,252}", host) and 0 < port < 65536
    return {"online": bool(s.get("configured") and s.get("online")), "people": [str(n) for n in s.get("nicknames") or []], "count": int(s.get("count") or 0),
            "slots": int(s.get("slots") or 0), "peak": int(s.get("todayPeak") or 0), "address": f"{host}:{port}" if good else "",
            "join": f"ts3server://{host}?port={port}" if good else ""}


def live():
    out = []
    for s in social("/live/browse").get("streams") or []:
        name = str(s.get("username") or "")
        if re.fullmatch(r"[A-Za-z0-9_-]{3,32}", name):
            out.append({"username": name, "name": str(s.get("displayName") or name), "picture": picture(s.get("avatarUrl"), account.API),
                        "title": str(s.get("title") or ""), "viewers": int(s.get("viewerCount") or 0)})
    return out


# --- going live ----------------------------------------------------------------

LIVE_KINDS = ("gaming", "irl", "music", "talk", "other")


def my_stream():
    """Your place to stream on Social, made the first time you need it. Holds
    the secret key: whoever has that can go live as you."""
    data = social("/live/me").get("stream")
    if not data:
        account.call("POST", "/live/me", {}, account.SOCIAL)
        data = social("/live/me").get("stream") or {}
    server, key = str(data.get("rtmpUrl") or ""), str(data.get("stream_key") or "")
    if not re.fullmatch(r"rtmps?://[A-Za-z0-9.-]+(:\d{1,5})?/[A-Za-z0-9_/-]+", server) or not re.fullmatch(r"[A-Za-z0-9_-]{8,128}", key):
        raise ApiError("DSnakes didn't say where to send the stream.")
    return {"id": int(data.get("id") or 0), "server": server, "key": key, "live": data.get("status") == "live", "viewers": int(data.get("viewerCount") or 0), "title": str(data.get("title") or ""),
            "kind": data.get("category") if data.get("category") in LIVE_KINDS else "other", "save": bool(data.get("save_vod")), "canSave": bool(data.get("ffmpegAvailable"))}


def describe_stream(title, kind, save):
    account.call("PATCH", "/live/me", {"title": title, "category": kind, "saveVod": save}, account.SOCIAL)


def end_stream():
    account.call("POST", "/live/me/end", {}, account.SOCIAL)


def moderate(username, action, **more):
    account.call("POST", f"/live/{username}/chat/moderate", {"action": action, **more}, account.SOCIAL)


# --- videos and tutorials: public, so without your account ---------------------

def uploaded(path):
    """The full address of something people uploaded to Social, or nothing."""
    base = account.SOCIAL.split("/api/")[0] + "/"
    url = urljoin(base, str(path or ""))
    a, b = urlsplit(url), urlsplit(base)
    return url if path and (a.scheme, a.netloc) == (b.scheme, b.netloc) and a.path.startswith("/uploads/") and ".." not in a.path else ""


def public(path, **query):
    query = {k: v for k, v in query.items() if v not in (None, "")}
    return account.request("GET", path + ("?" + urlencode(query) if query else ""), api=account.SOCIAL)


def token_of(row):
    token = str(row.get("slug_suffix") or row.get("id") or "")
    return token if re.fullmatch(r"[A-Za-z0-9]{1,40}", token) else ""


def video(row):
    return {"token": token_of(row), "title": str(row.get("title") or "Untitled"), "text": str(row.get("description") or ""), "name": str(row.get("author_name") or row.get("author_username") or ""),
            "picture": uploaded(row.get("thumbnail_url")), "url": uploaded(row.get("video_url")), "seconds": int(row.get("duration_seconds") or 0), "views": int(row.get("views_count") or 0)}


def videos(kind, after=None):
    page = public("/videos", type=kind, next=after)
    # Not the ones marked for adults: this window can't ask how old you are
    good = [video(v) for v in page.get("videos") or [] if not v.get("is_mature") and v.get("status") in (None, "ready", "published")]
    return [v for v in good if v["url"] and v["token"]], page.get("next")


def watched(token):
    with contextlib.suppress(ApiError):
        account.request("POST", f"/videos/{token}/view", {}, api=account.SOCIAL)


def tutorial(row):
    return {"token": token_of(row), "title": str(row.get("title") or "Untitled"), "text": str(row.get("excerpt") or ""), "name": str(row.get("author_name") or row.get("author_username") or ""),
            "picture": uploaded(row.get("cover_url")), "minutes": int(row.get("reading_minutes") or 1)}


def topics(language):
    return [{"slug": str(c["slug"]), "name": str(c["name"])} for c in public("/tutorials/categories", lang=language).get("categories") or []]


def tutorials(topic, words, page, language):
    data = public("/tutorials", q=words, category=None if words else topic, page=page, lang=language)
    rows = data.get("tutorials")
    if rows is None:  # no topic chosen: the best one, then the newest of all
        rows, seen = [data["top"]] if data.get("top") else [], set()
        for part in (data.get("categories") or {}).values():
            rows += part.get("tutorials") or []
        rows = [r for r in rows if not (r["id"] in seen or seen.add(r["id"]))]
    return [t for t in map(tutorial, rows) if t["token"]], bool(data.get("hasMore"))


class _Page(HTMLParser):
    """Keeps the plain shape of a tutorial and drops everything else: scripts,
    styles, forms, and pictures that aren't on DSnakes."""
    KEEP = {"p", "br", "h1", "h2", "h3", "h4", "ul", "ol", "li", "b", "strong", "i", "em", "u", "s", "pre", "code", "blockquote", "table", "tr", "td", "th", "hr", "div"}
    DROP = {"script", "style", "select", "textarea", "iframe", "svg", "button", "title"}

    def __init__(self):
        super().__init__()
        self.out, self.hidden, self.links = [], 0, []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in self.DROP:
            self.hidden += 1
        elif self.hidden:
            return
        elif tag == "a":
            href = attrs.get("href") or ""
            good = href.startswith(("https://", "http://")) or href.startswith("/") and not href.startswith("//")
            self.links.append(good)
            if good:
                self.out.append(f'<a href="{escape(urljoin("https://social.dsnakes.com/", href))}">')
        elif tag == "img":
            if uploaded(attrs.get("src")):
                self.out.append(f'<br><img src="{escape(uploaded(attrs.get("src")))}" width="560"><br>')
        elif tag in self.KEEP:
            self.out.append(f"<{tag}>")

    def handle_endtag(self, tag):
        if tag in self.DROP:
            self.hidden = max(0, self.hidden - 1)
        elif not self.hidden and tag == "a" and self.links:
            if self.links.pop():
                self.out.append("</a>")
        elif not self.hidden and tag in self.KEEP and tag not in ("br", "hr"):
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if not self.hidden:
            self.out.append(escape(data))


def read_tutorial(token, language):
    row = public(f"/tutorials/{token}", lang=language)
    body = str(row.get("body") or "")
    if re.search(r"<(p|div|h[1-6]|ul|ol|br|pre)\b", body, re.I):
        page = _Page()
        page.feed(body)
        page.close()
        body = "".join(page.out)
    else:  # the older ones are plain text
        body = "<p>" + escape(body).replace("\n\n", "</p><p>").replace("\n", "<br>") + "</p>"
    return {**tutorial(row), "body": body}


def streak_reminder(now, me):
    """The text to show, or nothing: in the evening, once a day, and only when
    there is a streak to lose. The puzzle's day ends at midnight UTC."""
    day = now.astimezone(timezone.utc).strftime("%Y-%m-%d")
    if not 17 <= now.hour < 23 or me.get("streak", 0) < 2 or me.get("played", True) or os.path.exists(NO_REMINDER):
        return None
    try:
        with open(REMINDED, encoding="utf-8") as f:
            if f.read() == day:
                return None
    except OSError:
        pass
    account._write_private(REMINDED, day)
    return f"You solved DSnakes Daily {me['streak']} days in a row. Play today's puzzle to keep it."


# --- sharing a picture ---------------------------------------------------------

def prepare(path):
    """The picture as (name, type, bytes) the server takes. Drawn anew, which
    leaves out what cameras and phones hide in it, such as where it was taken."""
    from PySide6.QtCore import QBuffer, QIODevice, Qt
    from PySide6.QtGui import QImageReader
    reader = QImageReader(path)
    reader.setAutoTransform(True)  # keep sideways photos upright
    reader.setDecideFormatFromContent(True)
    image = reader.read()
    if image.isNull():
        raise ApiError("This file is not a picture that can be shared.")

    def encode(img, kind, quality):
        buffer = QBuffer()
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        for key in img.textKeys():
            img.setText(key, "")
        img.save(buffer, kind, quality)
        return bytes(buffer.data())
    if max(image.width(), image.height()) > 4096:
        image = image.scaled(4096, 4096, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
    data = encode(image, "PNG", -1)
    if image.hasAlphaChannel() or len(data) < 1500000:
        if len(data) <= MAX_PICTURE:
            return "picture.png", "image/png", data
    for quality in (92, 82, 70):
        data = encode(image, "JPG", quality)
        if len(data) <= MAX_PICTURE:
            return "picture.jpg", "image/jpeg", data
    return "picture.jpg", "image/jpeg", encode(image.scaled(2048, 2048, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation), "JPG", 80)


def _put(kind, upload):
    """Sends a file. The answer has only its path; posts and videos want the full address."""
    return urljoin("https://social.dsnakes.com/", account.call("POST", f"/uploads/{kind}", api=account.SOCIAL, upload=upload)["url"])


MOST_PHOTOS = 6  # in one post


def share(paths, text, audience):
    """One picture or up to six in a post. Returns True when shared as asked; False when the server showed it to
    friends only, which it does for accounts on their first day."""
    urls = [_put("post", prepare(p)) for p in paths[:MOST_PHOTOS]]
    done = account.call("POST", "/posts", {"body": text, "imageUrl": urls[0], "audience": audience, **({"images": urls} if len(urls) > 1 else {})}, account.SOCIAL)
    return not (audience == "public" and (done.get("limitedReach") or done.get("audience") == "friends"))


def share_film(film, picture, title, words, short, seconds, audience, told):
    """Like share(), for a video: into Videos or Shorts on Social."""
    cover = _put("post", prepare(picture)) if picture else ""
    with open(film, "rb") as f:
        url = _put("video", ("video.mp4", "video/mp4", f.read(), told))
    done = account.call("POST", "/videos", {"type": "short" if short else "longform", "videoUrl": url, "title": title[:128], "description": words[:2000], "durationSeconds": max(1, round(seconds)),
                                            "audience": audience, **({"thumbnailUrl": cover} if cover else {})}, account.SOCIAL)
    return not (audience == "public" and (done.get("limitedReach") or done.get("audience") == "friends"))


# --- your look on every PC -----------------------------------------------------

def _plasma(script):
    out = subprocess.run(["busctl", "--user", "--json=short", "call", "org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell", "evaluateScript", "s", script],
                         capture_output=True, text=True, check=False)
    try:
        return json.loads(out.stdout)["data"][0] if out.returncode == 0 else ""
    except (ValueError, KeyError, IndexError):
        return ""


def _pins():
    text = _plasma("const t = panels().flatMap(p => p.widgets('org.kde.plasma.icontasks'))[0]; if (t) { t.currentConfigGroup = ['General']; print(JSON.stringify(t.readConfig('launchers', []))); }")
    try:
        found = json.loads(text)
    except ValueError:
        return None
    return clean({"pins": found if isinstance(found, list) else str(found).split(",")}).get("pins")


def clean(look):
    """Only what we know, however it got here: it ends up in commands."""
    out = {k: v for k, v in look.items() if k in KINDS and isinstance(v, str) and re.fullmatch(r"#?[A-Za-z0-9-]{1,40}", v)}
    pins = look.get("pins")
    if isinstance(pins, list):
        out["pins"] = [p for p in pins if isinstance(p, str) and re.fullmatch(r"(applications:[A-Za-z0-9._-]{1,120}\.desktop|preferred://(browser|filemanager))", p)][:40]
    return out


def my_look():
    try:
        with open(LOOK, encoding="utf-8") as f:
            look = clean(json.load(f))
    except (OSError, ValueError, AttributeError):
        look = {}
    pins = _pins()
    if pins is not None:
        look["pins"] = pins
    return look


def wear(look):
    look = clean(look)
    for kind in KINDS:
        if kind in look:
            subprocess.run(["dsnakesos-look", kind, look[kind]], capture_output=True, check=False)
    if look.get("pins"):
        _plasma("panels().flatMap(p => p.widgets('org.kde.plasma.icontasks')).forEach(t => { t.currentConfigGroup = ['General']; t.writeConfig('launchers', "
                + json.dumps(look["pins"]) + "); t.reloadConfig(); })")


def _seen():
    try:
        with open(SYNC, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def sync(start=False):
    """The newest look wins. Does nothing unless it was switched on."""
    seen = _seen()
    if seen is None and not start:
        return False
    seen = seen or {"version": 0, "look": None}
    there = account.get("/desktop/look")
    version = int(there.get("version") or 0)
    if version > int(seen["version"]):
        wear(there.get("look") or {})
        look = my_look()
    else:
        look = my_look()
        if look != seen["look"]:
            version = int(account.call("PUT", "/desktop/look", {"look": look, "version": version})["version"])
    account._write_private(SYNC, json.dumps({"version": version, "look": look}))
    return True
