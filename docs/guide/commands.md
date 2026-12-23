# Command guide

You never need the terminal for everyday use: **Settings** and the **App store** do it all with clicks. But it is quick once you know a few commands.

Open it with **Start > Konsole**. Type a command, press **Enter**. Capital letters matter: `Documents` and `documents` are two different folders. Paste with **Ctrl+Shift+V**, copy with **Ctrl+Shift+C**, stop something that is running with **Ctrl+C**.

Words in CAPITALS below are examples: put your own file or app name there.

> **About `sudo`:** it runs one command as administrator and asks for your password (nothing appears while you type it). Only use it with commands you understand or trust.

## Coming from Windows

| On Windows | Here | What it does |
|---|---|---|
| `dir` | `ls` | Lists what is in the folder |
| `cls` | `clear` | Empties the screen |
| `copy` | `cp` | Copies |
| `move`, `ren` | `mv` | Moves or renames |
| `del` | `rm` | Deletes, without a recycle bin |
| `type` | `cat` | Shows a text file |
| `ipconfig` | `ip address` | Shows your network addresses |
| `tasklist` | `ps aux` | Lists running programs |
| `taskkill /IM APP.exe` | `pkill APP` | Closes a program |
| `sfc /scannow` | Settings > Advanced > Check system files | Checks system files |
| `winget install APP` | `sudo pacman -S APP` | Installs an app |

## Finding your way

| Command | What it does exactly |
|---|---|
| `pwd` | Shows which folder you are in |
| `ls` | Lists files and folders here |
| `ls -la` | The same with hidden files, size, date and owner, one per line |
| `cd Downloads` | Goes into the folder Downloads |
| `cd ..` | Goes up one folder |
| `cd` | Goes back to your own home folder |
| `xdg-open .` | Opens this folder in the file manager |

## Files and folders

| Command | What it does exactly |
|---|---|
| `mkdir NEWFOLDER` | Makes a folder |
| `cp FILE COPY` | Copies a file. If COPY already exists it is overwritten without asking |
| `cp -r FOLDER COPY` | Copies a folder with everything in it |
| `mv OLD NEW` | Renames OLD to NEW, or moves it when NEW is a folder |
| `rm FILE` | Deletes a file at once. **It does not go to the bin and can't be undone** |
| `rm -r FOLDER` | Deletes a folder and everything in it, just as final |
| `kioclient move FILE trash:/` | Puts a file in the bin instead, so you can get it back |
| `cat FILE` | Prints a text file on the screen |
| `less FILE` | Shows a long text file page by page. Space is next page, `q` is quit |
| `nano FILE` | Edits a text file. Ctrl+O saves, Ctrl+X closes |
| `find . -name "*.pdf"` | Finds all PDF files in this folder and the folders below it |
| `grep -r "WORD" .` | Finds every line containing WORD in the files here and below |
| `du -sh *` | Shows how large each file and folder here is |
| `tar -xf FILE.tar.gz` | Unpacks an archive here |
| `unzip FILE.zip` | Unpacks a zip file here |

## Apps and updates

| Command | What it does exactly |
|---|---|
| `sudo pacman -Syu` | Updates everything: gets the newest list of packages, shows what will change, and installs it after you agree |
| `sudo pacman -S APP` | Installs APP and what it needs |
| `sudo pacman -Rns APP` | Removes APP, its system settings, and parts nothing else uses |
| `pacman -Ss WORD` | Searches apps you can install |
| `pacman -Qs WORD` | Searches apps you already have |
| `pacman -Qi APP` | Shows version, size and description of an installed app |
| `flatpak install flathub APP` | Installs an app from Flathub, separate from the system |
| `flatpak update` | Updates the Flathub apps |
| `paru -S APP` | Installs from the AUR, a collection made by users. Nobody checks these for you: only install what you trust |

Never use `pacman -Sy APP`. It installs something new against an old system, which can break things. Use `sudo pacman -Syu APP`.

## Windows programs

| Command | What it does exactly |
|---|---|
| `wine PROGRAM.exe` | Runs a Windows program and shows its messages, handy when it won't start |
| `wine msiexec /i SETUP.msi` | Installs an .msi file |
| `winecfg` | Opens the Windows settings for these programs |
| `wine uninstaller` | Opens the list of installed Windows programs, to remove one |
| `winetricks` | Adds extra parts, such as .NET or fonts |
| `wineserver -k` | Closes all Windows programs at once |

## What is my PC doing?

| Command | What it does exactly |
|---|---|
| `fastfetch` | Shows your system at a glance |
| `free -h` | Shows used and free memory. "available" is what apps can still use |
| `df -h` | Shows how full each disk is |
| `lsblk` | Lists disks and partitions |
| `top` | Live list of programs by processor use. `q` closes it |
| `ps aux \| grep APP` | Shows whether APP is running, with its number (PID) |
| `kill PID` | Asks the program with that number to close |
| `kill -9 PID` | Stops it immediately. Unsaved work is lost |
| `uname -r` | Shows the kernel version |
| `sensors` | Shows temperatures and fan speeds |

## Network

| Command | What it does exactly |
|---|---|
| `ip address` | Shows your network cards and addresses |
| `ping -c 4 dsnakes.com` | Sends 4 small messages and shows how long the answers take |
| `nmcli device wifi list` | Lists Wi-Fi networks nearby |
| `curl -O LINK` | Downloads the file behind a link into this folder |
| `ssh NAME@COMPUTER` | Opens a terminal on another computer |

## Services and problems

| Command | What it does exactly |
|---|---|
| `systemctl status NAME` | Shows whether a background service runs, with its last messages |
| `sudo systemctl restart NAME` | Stops the service and starts it again |
| `sudo systemctl enable --now NAME` | Starts it now, and every time the PC starts |
| `sudo systemctl disable --now NAME` | Stops it now, and no longer starts it by itself |
| `systemctl --failed` | Lists what did not start |
| `journalctl -b -p warning` | Shows warnings and errors since the PC started. `q` closes it |
| `systemctl reboot` | Restarts the PC |
| `systemctl poweroff` | Turns the PC off |

## Permissions

| Command | What it does exactly |
|---|---|
| `chmod +x FILE` | Allows a file to run as a program |
| `sudo chown $USER FILE` | Makes you the owner of a file |
| `passwd` | Changes your password |

## Getting help

| Command | What it does exactly |
|---|---|
| `man COMMAND` | Opens the full manual of a command. `q` closes it |
| `COMMAND --help` | A short list of its options |
| `history` | Shows the commands you typed before |

The **Up** key brings back your last command, and **Tab** finishes a name you started typing.

## Never run these

If a website or a "helpful" stranger tells you to type one of these, don't:

- `sudo rm -rf /` or `rm -rf ~` deletes the whole system, or all your files
- `curl LINK | sudo bash` runs a stranger's script as administrator, unseen
- `dd ... of=/dev/sda` overwrites an entire disk
- `chmod -R 777 /` removes all protection from your system
