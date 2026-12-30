# Changelog

Tracks what actually changed between DsnakesOS ISO builds — kernel, package
list, and shell customizations — so someone reinstalling or upgrading can see
what's different before they do it. Follows the spirit of
[Keep a Changelog](https://keepachangelog.com/); dates are UTC.

There is no public release yet.

## Unreleased (0.2.0)

- DSnakes Notes (`Meta+Shift+N`): quick notes, lists to tick off, reminders, and one note in the desktop widget. Plain text files in Documents/Notes.
- DSnakes Timer: alarms and a stopwatch, and any number of minutes for a timer.
- Notifications (`Meta+N`): our own bell with everything you missed, sorted by app.
- A calendar under the notifications, with your alarms and reminders.
- Alarms and reminders on a connected phone. Off until you turn it on in DSnakes Phone.
- DSnakes Notes takes over colours, pins and reminders that DSnakes Browse brings from another device.
- DSnakes Fix: finds out why the internet, sound, Bluetooth, the printer or the taskbar doesn't work, and repairs what it can.
- DSnakes Recorder: your voice or the sound of the PC.
- DSnakes Storage: what fills the disk, the biggest files, old downloads, and what is safe to clean up.
- Our own window frames and buttons for all five themes, and our own mouse pointers.
- A DsnakesOS logo: at start-up, in the installer, in About and as a wallpaper.
- Icons in our own style for the quick settings and the taskbar.
- A picture for every DSnakes game.
- A screensaver. Off until you turn it on.
- Icons in our own style in Settings, Hello and Help.
- What is playing, with pause and next, in the quick settings.
- The lock screen follows the theme, and can move.
- Six more wallpapers, and icons in their own colour for Social and Games.
- Our own folder icons in the colour of the theme, and icons for the terminal, app store, screenshots and calculator.
- Quick settings by the clock (`Meta+A`): sound, network, Bluetooth, brightness, night light, Do not disturb, Game Mode and more.
- Our own Task Manager (`Ctrl+Shift+Esc`): apps with all their programs together, graphs, and what starts with the PC.
- Sign-in screen in our colours, with a DSnakes picture for users without one.
- The installer opens from a window that says what it is doing, instead of a terminal, and has our colours.
- Copy text from the screen (`Meta+Shift+T`, or right-click a picture). Read on the PC itself.
- Convert or make smaller: right-click photos, videos and sound. New files come next to the old ones.
- Up to six photos in one post on DSnakes Social.
- DSnakes Friends: voice messages with sound, photos, reactions, and names in group chats.
- The help pages in Dutch and Polish, opened in the language of the PC.
- Signing in, Move in from Windows and the questions about Windows programs in Dutch and Polish.
- DSnakes News on the desktop shows the latest stories while today's list is still empty.
- **Fixed: DsnakesOS now survives installation.** Before, only the live USB was customised and an installed PC was plain CachyOS.
- **Fixed:** the Windows Mode desktop was never applied (wrong setting name), `.exe` files didn't open with Wine (outdated file type), and .NET support was switched off in new Wine setups.
- DSnakes Social, Games and News on the taskbar; Search, Tools and Music in the Start menu.
- **DSnakes Live:** a small studio to go live on DSnakes Social without other programs. Scenes with smooth changes, ready-made starts, round cameras, text, countdown, clock and chat in the picture, live chat, a sound mixer, recording, clips of the last 30 seconds, and keys that work inside a game.
- **For streamers:** keep the whole stream as a video on the PC, mark moments and make clips of them, polls and goals in the picture, sounds, automatic answers, blocked words, a winner from the chat, a check before you go live and a summary afterwards.
- **Share a video on DSnakes Social:** cut out the best part, wide or upright for Shorts.
- **Fixed:** sharing a picture on DSnakes Social was refused by the server.
- **My Games:** Steam, Epic, GOG, Amazon, Lutris, the games on the PC and those of DSnakes in one window.
- **DSnakes Watch and Tutorials:** videos, shorts and guides from DSnakes Social in their own window.
- **Ring for calls:** the PC rings when a friend calls you on DSnakes Social. Off until you switch it on.
- One message instead of two when an update needs a restart.
- **DSnakes Backup**: your files to a USB disk with one button, older versions kept, and back again. It also shows how to go back to before an update.
- **DSnakes Phone**: files, messages and the clipboard between the PC and your phone, with KDE Connect.
- **Dutch and Polish** in Settings, Hello, Update, Backup, Phone, Friends, Music and the Timer. The help pages, Move in from Windows and the Wine questions are still English.
- **Fixed: a download that dies no longer freezes the installer or an update.** It goes on with the next server after 10 seconds, and the installer tries three times.
- **A short tour** in Hello for people who are new here.
- **DSnakes Family:** screen time, hours and closed apps for a child with their own account, and a filter for adult websites.
- **Weather on the desktop**, from Open-Meteo, for the town you choose. Off until you choose one.
- **Will it work on this PC?** A check on the USB desktop before you install.
- **DSnakes Start menu**, laid out like Windows 11: search on top, pinned apps, all apps, today on DSnakes, power at the bottom. Right-click Start for Task Manager, Disk Management and the terminal. KDE's own menu is still there: right-click Start > Show Alternatives.
- **Settings**: everyday settings under names Windows users know, one search box, and about 140 items. Pages for privacy, accessibility, updates and backup, and an Advanced page with kernels, drivers, disks, firewall, encrypted DNS, services, scheduled tasks, logs and repair tools.
- **Windows apps** page and tool: install, remove, extra parts, reset. Wine is now retried during installation and offered again if it's missing.
- **Command guide** (`docs/guide/commands.md`, also in the Start menu): the most used commands, what each does, and their Windows equivalents.
- **DSnakes Today** on the desktop: game of the day and the latest DSnakes News, in six languages.
- DSnakes lock screen, and the snake greets you in the terminal.
- Start menu search offers DSnakes Search below your apps and files.
- Firefox starts with DSnakes Search, home page and bookmarks.
- Optional DSnakes account (with two-step login) and clickable desktop notifications.
- **DSnakes Hello**, our own welcome app instead of CachyOS Hello: choose your look, tick apps and install them in one go, gaming, Windows apps, and a PC check-up that finds common problems. It opens the first time you sign in.
- **Move in from Windows** copies your files from a Windows disk without changing it.
- **Game Mode** (Meta+Shift+G): full speed, no pop-ups, no screen lock.
- Type the name of a DSnakes game in Start to play it.
- A weekly check-up that only speaks up when something needs attention.
- TeamSpeak 6 in Get apps, from Flathub.
- **Help pages** that work offline, with one search box: coming from Windows, apps, Windows programs, gaming, shortcuts, safety, fixing problems, commands and installing.
- Windows shortcuts Meta+I (Settings) and Ctrl+Shift+Esc (Task Manager).
- **DSnakes Glass**: a flat, frosted taskbar, menus and terminal with round corners, centred taskbar icons and the Inter font.
- Social and Games use their own logos; every other app has one clean symbol. DSnakes profile pictures and four wallpapers.
- Real DSnakes logos, new wallpaper, app icons, colours, login screen, installer and boot menu.
- The image is packed with zstd: faster to build and to use.
- Builds boot the image in a virtual machine and save screenshots.

### Added (December 24, 2026)
- **Update**: one button for the system, DsnakesOS, DSnakes Browse and store apps, without a terminal. It checks for space and internet first, says what to do when something is wrong, and never restarts by itself.
- Signed updates for DsnakesOS and DSnakes Browse from two places, so a server that is down doesn't hold back other updates. Not switched on yet.

### Fixed (December 23, 2026)
- "Install updates" opened the App store, which only knows its own apps.
- Repair package keys now also restores our own keys.
- Printers, Disk health and App permissions in Settings open their page; the packages for them were missing.
- The installer no longer has a page to choose a desktop: there is only one.
- DSnakes Browse comes along in our own update source.
- Tried in Hyper-V: a bigger screen for the installer, "Virtual machine" instead of "Graphics: Unknown", and Hello no longer says "USB stick" there.
- The installer warns when the disk is smaller than 40 GB.
- Without Firefox the taskbar shows DSnakes Browse once.
- The 24-hour clock also counts for English with an American place.
- CachyOS Hello and its package installer are out of Start; DSnakes Hello and Discover do the same.
- An installed PC waited in the start menu for ever: the installer made an empty "CachyOS" entry, so the default was no kernel. The menu has the DSnakes picture now.
- A driver that can't be downloaded no longer stops the installation.

### Added (December 23, 2026)
- The taskbar clock is a 24-hour clock with day/month/year, in every language.
- DSnakes Browse 0.1.0 (a build from before its release) next to Firefox, on the taskbar and in Start.
- App packs in Hello and in the installer.
- Every image is now installed on an empty disk in a virtual machine before we trust it.
- Start-up animation (a snake around the diamond) on the USB image and installed PCs, and the same while signing in.
- DSnakes sounds.
- Five themes: DSnakes, Gaming, Social, Diamond and Light. Our own windows, Start and DSnakes Today follow them.
- Moving wallpaper that stands still on battery and behind windows that fill the screen. Off by default.
- DSnakes Music, with media keys. A hidden Snake game.
- With a DSnakes account: level and XP in Start, DSnakes Friends (messages, requests, TeamSpeak with Join), and sharing pictures or a screenshot (Meta+Alt+S).
- "The same look on every PC".
- An About page in DSnakes Hello: DSnakes, DsnakesOS, and thanks to CachyOS, KDE and Wine.
- DSnakes Timer: focus time without pop-ups, a timer, and turning the PC off later. Nothing runs while it waits.
- Lighter desktop: one switch for slower PCs. The check-up suggests it on PCs with little memory.
- Type a Windows name in Start ("Notepad", "Control Panel") and it shows what does that here.
- Calculator, Paint-like drawing, photos and PDF reader are installed from the start. More apps in Get apps: LocalSend, ONLYOFFICE, Heroic, ProtonUp-Qt, Haruna, Elisa, HandBrake, Calibre, FileZilla.
- Signed update source for DsnakesOS itself, ready to be switched on.

### Fixed
- The installer did not start: Arch had a newer partitioning library than CachyOS's installer was built for. The USB now gets the matching one.
- Ctrl+Shift+Esc did not open the Task Manager: the program was missing from the USB image.
- "Your look" in DSnakes Hello shows what is active now.
- The installer step now runs before the start-up files are made, so they include our start-up animation.

## 0.1.0 (August 2026, test build only)

- First image that built: CachyOS desktop with early DsnakesOS files on top.
