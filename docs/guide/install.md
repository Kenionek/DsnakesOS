# Install DsnakesOS

> **DsnakesOS is still being tested.** Try it in a virtual machine or on a spare PC first, and make a backup before you install it on a PC with files you need.

## What you need

- A PC with a 64-bit Intel or AMD processor, 4 GB of memory (8 is better) and 40 GB of free space
- A USB stick of 8 GB or more. Everything on it is erased
- Internet during the installation

## Put it on a USB stick

- On Windows: use **Rufus** or **balenaEtcher**. Choose the ISO file, then the USB stick.
- On Linux: use **Impression** or **balenaEtcher**.

## Start from the stick

- Turn the PC off, and on again while you keep tapping the key for the boot menu. That's often F12, F11, F9 or Esc.
- Choose the USB stick, then DsnakesOS.
- It doesn't start? Turn off **Secure Boot** in the BIOS settings.

You can now look around. Nothing on the PC changes yet.

## Install

- Open **Install DsnakesOS** on the desktop.
- Choose your language, time zone and keyboard.
- Choose where to install. **Erase disk** removes everything on that disk, Windows and files included. **Install alongside** keeps Windows and shares the disk.
- On the USB desktop, open DSnakes Hello and choose **Will it work on this PC?** It looks at Wi-Fi, sound, graphics and the disk, and warns you about a Windows disk.
- Leave **btrfs** as the file system if you want snapshots.
- Tick **encrypt** on a laptop.
- On the page with packages, you can tick **Office** or a pack under **Apps for what you do**. You can also add them later in DSnakes Hello, which has more apps.
- Read the summary. After you choose Install, there is no way back.

It takes 10 to 30 minutes, depending on your internet. Restart and take out the stick.

## Next to Windows

- First, in Windows: make a backup, turn off Fast Startup, and save your BitLocker recovery key if you use BitLocker.
- After installing you choose between Windows and DsnakesOS each time the PC starts.
