#!/usr/bin/env python3
"""The DSnakes icon theme: folders in the accent colour, and the apps that every
desktop has. Everything else comes from Breeze.   make_icons.py [PREVIEW.png]"""
import os
import sys

from make_themes import ROOT

# KDE fills in the accent colour of the desktop here
STYLE = '<style id="current-color-scheme" type="text/css">.ColorScheme-Highlight { color:#4caf50; }</style>'
LINE = 'fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" stroke-opacity=".95"'
SIGNS = {  # on the front of the folder, around 32,39
    "folder": "", "folder-documents": f'<path d="M25 33h14M25 39h14M25 45h9" {LINE}/>', "folder-download": f'<path d="M32 31v13M26.5 39l5.5 5.5l5.5-5.5M25 48h14" {LINE}/>',
    "folder-pictures": f'<path d="M23 47l7-9l5 6l3-3.5l5 6.5z" {LINE}/><circle cx="38" cy="34" r="2.4" fill="#fff"/>',
    "folder-music": f'<path d="M29 45V33l10-2.5v12" {LINE}/><circle cx="26.4" cy="45" r="3" fill="#fff"/><circle cx="36.4" cy="42.6" r="3" fill="#fff"/>',
    "folder-videos": '<path d="M27.5 31.8a1.4 1.4 0 0 1 2.1-1.2l11 6.8a1.4 1.4 0 0 1 0 2.4l-11 6.8a1.4 1.4 0 0 1-2.1-1.2z" fill="#fff" fill-opacity=".95"/>',
    "user-home": f'<path d="M22.5 39.5L32 31l9.5 8.5M25.5 38v9.5h13V38" {LINE}/>', "user-desktop": f'<path d="M23 32h18v11H23zM29 48h6M32 43.500v4.5" {LINE}/>',
    "folder-games": f'<path d="M28 36v6M25 39h6" {LINE}/><circle cx="37" cy="41" r="1.9" fill="#fff"/><circle cx="41" cy="37" r="1.9" fill="#fff"/>',
    "folder-remote": f'<path d="M26 46a4.5 4.5 0 0 1 .4-9a6.5 6.5 0 0 1 12.2-1.200a5.2 5.2 0 0 1 .4 10.200z" {LINE}/>',
    "folder-favorites": '<path d="M32 30.500l2.7 5.600l6.1.8l-4.5 4.200l1.2 6.100l-5.5-3l-5.5 3l1.2-6.100l-4.5-4.200l6.1-.8z" fill="#fff" fill-opacity=".95"/>'}
SAME = {"folder": "inode-directory system-file-manager org.kde.dolphin folder-open folder-green stock_folder", "folder-documents": "folder-text", "folder-download": "folder-downloads",
        "folder-pictures": "folder-image folder-images", "folder-music": "folder-sound", "folder-videos": "folder-video", "folder-remote": "folder-cloud folder-network",
        "folder-favorites": "folder-bookmark folder-bookmarks", "user-home": "folder-home"}
APPS = {  # name: colours, drawing, other names
    "utilities-terminal": ("#3b4a41", "#1b231e", f'<path d="M18 24l9 8l-9 8" {LINE.replace("2.6", "4.5").replace("#fff", "#7fe08a")}/><path d="M32 42h14" {LINE.replace("2.6", "4.5")}/>', "org.kde.konsole konsole terminal"),
    "plasmadiscover": ("#4a9dff", "#1f63d6", f'<path d="M17 25h30l-2.5 21a4 4 0 0 1-4 3.500h-17a4 4 0 0 1-4-3.500z" fill="#fff"/><path d="M25 30v-7a7 7 0 0 1 14 0v7" {LINE.replace("2.6", "3.6").replace("#fff", "#1f63d6")}/>'
                       f'<path d="M25 24.500v-1.500a7 7 0 0 1 14 0v1.5" {LINE.replace("2.6", "3.6")}/>', "org.kde.discover system-software-install"),
    "spectacle": ("#ffb347", "#ee7c2b", f'<path d="M17 26v-5a4 4 0 0 1 4-4h5M38 17h5a4 4 0 0 1 4 4v5M47 38v5a4 4 0 0 1-4 4h-5M26 47h-5a4 4 0 0 1-4-4v-5" {LINE.replace("2.6", "4.2")}/><circle cx="32" cy="32" r="6.5" fill="#fff"/>', "org.kde.spectacle"),
    "accessories-calculator": ("#8b97a8", "#566175", '<rect x="17" y="15" width="30" height="9.5" rx="3" fill="#fff"/>' + "".join(
        f'<rect x="{x}" y="{y}" width="8" height="8" rx="2.6" fill="{"#ffd180" if x == 39 else "#fff"}"/>' for x in (17, 28, 39) for y in (29, 41)), "org.kde.kcalc kcalc")}


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">{body}</svg>\n'


def folder(sign):
    accent = 'class="ColorScheme-Highlight" fill="currentColor"'
    back = "M6 17a6 6 0 0 1 6-6h11.500a6 6 0 0 1 4.3 1.800l2.6 2.700a5 5 0 0 0 3.6 1.500H52a6 6 0 0 1 6 6v24a6 6 0 0 1-6 6H12a6 6 0 0 1-6-6z"
    front = "M6 28a5 5 0 0 1 5-5h42a5 5 0 0 1 5 5v19a7 7 0 0 1-7 7H13a7 7 0 0 1-7-7z"
    return svg(STYLE + '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".30"/><stop offset=".5" stop-color="#fff" stop-opacity=".06"/>'
               '<stop offset="1" stop-color="#000" stop-opacity=".16"/></linearGradient></defs>'
               f'<path d="{back}" {accent}/><path d="{back}" fill="#000" fill-opacity=".36"/><path d="{front}" {accent}/><path d="{front}" fill="url(#g)"/>'
               f'<path d="M11.5 23.700h41" stroke="#fff" stroke-opacity=".45" stroke-width="1.2" stroke-linecap="round"/>{sign}')


# Small signs in one colour. Without these, "NAME-symbolic" would become our folder.
PLAIN = {"user-desktop-symbolic": '<path d="M2.500 3.500h11v7.500h-11zM5.500 13.500h5M8 11v2.500" fill="none" stroke="currentColor" stroke-width="1.100" stroke-linejoin="round" stroke-linecap="round"/>',
         "user-home-symbolic": '<path d="M2 8l6-5l6 5M3.500 7v6.500h9V7" fill="none" stroke="currentColor" stroke-width="1.100" stroke-linejoin="round" stroke-linecap="round"/>',
         "folder-symbolic": '<path d="M2 12.500v-9h4l1.500 1.500H14v7.500z" fill="none" stroke="currentColor" stroke-width="1.100" stroke-linejoin="round"/>'}
TEXT = '<style id="current-color-scheme" type="text/css">.ColorScheme-Text { color:#eceeed; }</style>'


def main():
    main_theme = ROOT / "icons/dsnakes"
    for theme, parent, title in ((main_theme, "breeze-dark", "DSnakes"), (ROOT / "icons/dsnakes-light", "breeze", "DSnakes Light")):
        theme.mkdir(parents=True, exist_ok=True)
        head = f"[Icon Theme]\nName={title}\nComment=Folders and apps of DsnakesOS\nInherits={parent},hicolor\nFollowsColorScheme=true\nExample=folder\n"
        folders = "Directories=places/scalable,apps/scalable,status/scalable\n" + "".join(
            f"\n[{part}/scalable]\nSize=64\nMinSize=16\nMaxSize=512\nType=Scalable\nContext={context}\n" for part, context in (("places", "Places"), ("apps", "Applications"), ("status", "Status")))
        (theme / "index.theme").write_text(head + folders)
        if theme != main_theme:  # the same drawings
            for part in ("places", "apps", "status"):
                (theme / part).unlink(missing_ok=True)
                (theme / part).symlink_to(f"../dsnakes/{part}")
    drawn = {}
    for part, items in (("places", {n: (folder(s), SAME.get(n, "")) for n, s in SIGNS.items()}),
                        ("apps", {n: (svg(f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>'
                                          f'<rect x="5" y="5" width="54" height="54" rx="14" fill="url(#g)"/>{body}'), more) for n, (a, b, body, more) in APPS.items()})):
        out = main_theme / part / "scalable"
        out.mkdir(parents=True, exist_ok=True)
        for name, (text, others) in items.items():
            (out / f"{name}.svg").write_text(text)
            drawn[name] = text
            for other in others.split():
                link = out / f"{other}.svg"
                link.unlink(missing_ok=True)
                link.symlink_to(f"{name}.svg")
    for name, body in PLAIN.items():
        (main_theme / "places/scalable" / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">{TEXT}<g class="ColorScheme-Text">{body}</g></svg>\n')
    if len(sys.argv) > 1:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtCore import QByteArray, QRectF
        from PySide6.QtGui import QGuiApplication, QImage, QPainter
        from PySide6.QtSvg import QSvgRenderer
        app = QGuiApplication([])
        sheet = QImage(1100, 560, QImage.Format.Format_RGB32)
        sheet.fill(0x1a211d)
        painter = QPainter(sheet)
        for i, text in enumerate(drawn.values()):
            x, y = 20 + i % 8 * 134, 20 + i // 8 * 260
            for size, dy in ((112, 0), (48, 130), (22, 190)):
                recoloured = text if i % 3 or size == 112 else text.replace("#4caf50", "#c75bff")
                QSvgRenderer(QByteArray(recoloured.encode())).render(painter, QRectF(x, y + dy, size, size))
        painter.end()
        sheet.save(sys.argv[1])
        del app


if __name__ == "__main__":
    main()
