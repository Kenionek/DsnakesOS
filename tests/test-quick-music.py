#!/usr/bin/env python3
"""The music part of the quick settings, with stand-in players on a D-Bus of
its own. Needs python-dbus and python-gobject.   dbus-run-session -- test-quick-music.py"""
import importlib.machinery
import importlib.util
import os
import subprocess
import sys
import time
from pathlib import Path

import dbus

QUICK = Path(__file__).resolve().parent.parent / "settings/rootfs/usr/bin/dsnakesos-quick"
PLAYER = '''
import sys, dbus, dbus.service, dbus.mainloop.glib
from gi.repository import GLib
dbus.mainloop.glib.DBusGMainLoop(set_as_default=True)
name, status, title, cover = sys.argv[1:]
class Player(dbus.service.Object):
    status = status
    @dbus.service.method("org.freedesktop.DBus.Properties", in_signature="s", out_signature="a{sv}")
    def GetAll(self, face):
        return {"PlaybackStatus": self.status, "CanGoNext": True, "CanGoPrevious": False,
                "Metadata": dbus.Dictionary({"xesam:title": title, "xesam:artist": dbus.Array(["Snake", "Diamond"], signature="s"), "mpris:artUrl": cover}, signature="sv")}
    @dbus.service.method("org.mpris.MediaPlayer2.Player")
    def PlayPause(self):
        self.status = "Paused" if self.status == "Playing" else "Playing"
    @dbus.service.method("org.mpris.MediaPlayer2.Player")
    def Next(self):
        self.status = "Stopped"
bus = dbus.SessionBus()
player = Player(dbus.service.BusName("org.mpris.MediaPlayer2." + name, bus), "/org/mpris/MediaPlayer2")
print("ready", flush=True)
GLib.MainLoop().run()
'''
loader = importlib.machinery.SourceFileLoader("quick", str(QUICK))
quick = importlib.util.module_from_spec(importlib.util.spec_from_loader("quick", loader))
sys.dont_write_bytecode = True
loader.exec_module(quick)

assert os.environ.get("DBUS_SESSION_BUS_ADDRESS"), "start this with dbus-run-session"
assert quick.music() is None and quick.play("next") is False, "nothing plays yet"
running = []
try:
    for args in (("aaa", "Paused", "Old song", "https://example.com/a.jpg"), ("zzz", "Playing", "New song", "file:///tmp/cover.jpg")):
        running.append(subprocess.Popen([sys.executable, "-c", PLAYER, *args], stdout=subprocess.PIPE, text=True))
        assert running[-1].stdout.readline() == "ready\n"
    now = quick.music()
    assert (now["title"], now["artist"], now["playing"], now["next"], now["previous"], now["cover"]) == ("New song", "Snake, Diamond", True, True, False, "file:///tmp/cover.jpg"), now
    assert quick.change("music", "play") and [p["playing"] for p in quick.players(dbus.SessionBus())] == [False, False]
    assert quick.music()["cover"] == "", "a picture from the internet is not loaded"
    try:
        quick.change("music", "reboot")
    except KeyError:
        pass
    else:
        raise AssertionError("it took a command it doesn't know")
    assert quick.change("music", "next") and quick.music()["title"] == "New song", "a player that stopped goes away"
finally:
    for one in running:
        one.kill()
        one.wait()
time.sleep(0)
print("quick music OK")
