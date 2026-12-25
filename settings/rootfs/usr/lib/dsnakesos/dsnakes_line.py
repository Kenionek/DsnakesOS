"""An open line to DSnakes Social for what can't wait: calls and live chat.

Speaks the little of Socket.IO that is needed over ordinary web requests: one
question that the server answers when there is news, or after half a minute."""
import json
import re
import urllib.request

import dsnakes_account as account


class Lost(Exception):
    """The connection ended; start a new one."""


class Line:
    def __init__(self, room="", hello=None, **who):
        self.room, self.hello = f"{room}," if room else "", hello or []
        self.url = account.SOCIAL.split("/api/")[0] + "/socket.io/?EIO=4&transport=polling"
        welcome = self.ask()
        if not welcome.startswith("0"):
            raise Lost
        self.url += "&sid=" + re.sub(r"[^A-Za-z0-9_-]", "", json.loads(welcome[1:])["sid"])
        self.say(f"40{self.room}" + json.dumps({"token": account.access_token(), **who}))

    def ask(self, data=None):
        request = urllib.request.Request(self.url, data=data, headers={"User-Agent": account.USER_AGENT, **({"Content-Type": "text/plain;charset=UTF-8"} if data else {})})
        try:
            with urllib.request.urlopen(request, timeout=70) as answer:
                return answer.read(1 << 20).decode("utf-8", "replace")
        except (OSError, ValueError) as e:
            raise Lost(getattr(e, "code", 0)) from None

    def say(self, text):
        self.ask(text.encode())

    def tell(self, name, *what):
        self.say(f"42{self.room}" + json.dumps([name, *what]))

    def close(self):
        self.say(f"41{self.room}\x1e1")

    def news(self):
        """What the server says, one event at a time."""
        while True:
            for packet in self.ask().split("\x1e"):
                kind, rest = packet[:2], packet[2:].removeprefix(self.room)
                if packet == "2":
                    self.say("3")
                elif packet.startswith("1") or kind == "41":
                    raise Lost
                elif kind == "40":  # let in
                    for name, *what in self.hello:
                        self.tell(name, *what)
                    yield "open", {}
                elif kind == "44":  # not let in: the token was too old
                    account.access_token(force=True)
                    raise Lost
                elif kind == "42":
                    try:
                        name, *more = json.loads(rest)
                        yield name, more[0] if more and isinstance(more[0], dict) else {}
                    except (ValueError, TypeError):
                        pass
