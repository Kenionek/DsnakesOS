# Safety and backups

## Do I need a virus scanner?

Not for normal use. Install from the App store, keep the system updated, and be careful with what you download elsewhere. No system protects you from typing your password on a fake website.

## Five habits that matter most

- **Install updates** every week or two: type **Update** in Start. One button updates the system, DsnakesOS, DSnakes Browse and your store apps. You choose when to restart.
- **Use a password manager**, and a different password for every site. Bitwarden and KeePassXC are in DSnakes Hello > Get apps.
- **Turn on two-step login** for your mail and your DSnakes account.
- **Make backups.** See below.
- **Never paste a command you don't understand**, above all one with `sudo`. A website that asks you to open a terminal to "prove you are human" is always a scam.

## A password window appears

It should only appear after you did something: installing an app, or changing a system setting. If it comes out of nowhere, choose Cancel.

## Backups and snapshots are not the same

| | Snapshot | Backup |
|---|---|---|
| Helps when | an update breaks the system | your disk breaks, or the PC is stolen |
| Where | on the same disk | on another disk or online |
| Your own files | not included | included |

You want both. Snapshots are in Settings > Advanced, if you chose btrfs during installation. For backups, open **DSnakes Backup** in Start, plug in a USB disk and choose **Back up now**. Older versions of changed files stay on the disk, and nothing is ever removed. **Put files back** returns what is missing on your PC and never overwrites what you have. The disk isn't locked with a password, so keep it in a safe place.

## Children on this PC

Give your child their own account of the type **Standard**, then open **DSnakes Family** in Start. You choose how long and between which hours they can use the PC, and which kinds of apps are closed for them. They get a message before the time is up, and then the screen locks. **Half an hour extra** gives them more time today.

**Block adult websites** counts for everyone on the PC. No filter catches everything, and someone who starts the PC from a USB stick gets around all of this.

## Laptop lost or stolen?

A sign-in password doesn't stop someone who takes out the disk. Only **encryption** does, and you choose that while installing DsnakesOS. Don't lose that password: nobody can recover it, we can't either.

## What DsnakesOS sends

- DsnakesOS itself sends no statistics or reports.
- The Start menu and DSnakes Today get the game of the day and headlines from DSnakes. As with any website, the server sees your internet address.
- If you choose a town for the weather, the widget asks open-meteo.com for the weather there. It gets the place, rounded to about a kilometre. Without a town nothing is sent.
- What you search with DSnakes Search goes to DSnakes Search. What you only type in the Start menu stays on your PC.
- If you sign in to a DSnakes account, the PC fetches your notifications every few minutes.
