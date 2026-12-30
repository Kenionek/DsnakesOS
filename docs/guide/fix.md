# Fix a problem

Start with **DSnakes Fix**: type `fix` in Start. It finds out why the internet, sound, Bluetooth, the printer or the taskbar doesn't work, and has a button to repair it.

For everything else there is **DSnakes Hello > PC check-up**. It finds the most common causes. And try a restart: it really does solve a lot.

## No sound

- Click the speaker near the clock and choose the right output. A monitor connected by HDMI often takes over.
- Settings > System > Sound: check that the volume isn't zero and the profile isn't Off.
- Still nothing? Type `systemctl --user restart pipewire wireplumber` in Konsole. That restarts only the sound.

## No Wi-Fi or internet

- Click the network icon near the clock. Is Wi-Fi on, and Airplane mode off?
- No networks at all? Some laptops have a key or switch for Wi-Fi.
- Connected, but pages don't open? Turn off Settings > Advanced > Encrypted DNS and try again.
- No Wi-Fi hardware found: connect a cable, or share your phone's internet by USB, and install updates. Then restart.

## The screen stays black after an update

- Wait two minutes first.
- Restart, and choose an older or different kernel in the start menu of the PC, if it is listed there.
- Are there snapshots in that menu? Choose the newest one from before the update. Your own files stay as they are.
- With an NVIDIA card: press **Ctrl+Alt+F3**, sign in, and type `sudo chwd -a`. It installs the right driver again.

## Updates fail

The Update window says what went wrong and has a button for it. As long as it says that nothing was changed, you can restart safely. **The update stopped halfway?** Leave the PC on and choose *Try again*: that finishes it.

In the terminal the messages are:

| It says | What to do |
|---|---|
| unable to lock database | Settings > Advanced > Unlock updates |
| invalid or corrupted package (PGP signature) | Settings > Advanced > Repair package keys |
| failed retrieving file, or very slow | Settings > Advanced > Find the fastest download servers |
| not enough free disk space | Settings > Advanced > Clean up |
| exists in filesystem | Ask before you force anything: you could overwrite something you need |

## An app hangs

Press **Meta+Ctrl+Esc** and click its window. Or right-click Start > Task Manager and end it there.

## The whole PC hangs

- Press **Ctrl+Alt+F3**. If you see a sign-in text, sign in and type `systemctl reboot`.
- Nothing happens? Hold the power button for ten seconds. Unsaved work is lost.

## The taskbar or desktop is gone or messy

- Settings > Personalise > **Back to the DSnakes look** puts it back.
- No taskbar at all? Press **Alt+Space**, type `konsole`, and there `systemctl --user restart plasma-plasmashell`.

## Bluetooth doesn't connect

Remove the device in Settings > System > Bluetooth, put it in pairing mode again and add it. Headphones that were paired with a phone nearby often connect to that first.

## The clock is wrong next to Windows

Windows and Linux store the time differently. Type `sudo timedatectl set-local-rtc 1` in Konsole to follow Windows.

## Ask for help

Tell people what you did, what you expected and what happened, with the exact message. This shows your system without personal details: `fastfetch`. This shows recent errors: `journalctl -b -p err`. Read through what you post, because logs can contain names of files and networks.
