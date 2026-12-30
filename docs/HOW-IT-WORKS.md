# How DsnakesOS is put together

DsnakesOS is a thin layer on [CachyOS](https://cachyos.org/): its packages, kernel and installer, plus what is in this repository.

| Folder | Where it goes |
|---|---|
| `settings/rootfs` | the live image and every installed PC: the desktop, the DSnakes apps and the defaults |
| `settings/live-rootfs` | the live image only: how the installer looks |

## DSnakes Network

DSnakes Social, Games, News, Search and Music are on the taskbar and in the Start menu. They are only defaults: you can change or remove all of them.

- An account is optional. Everything on the PC works without one.
- What you type in the Start menu is only sent to DSnakes Search when you pick that result.
- The help page *Safety and privacy* lists everything DsnakesOS sends, and how to switch it off.

## Your settings

Our defaults never replace what you chose yourself. An update can improve a default, but your own settings always win.

## Updates

One **Update** button updates the system, DsnakesOS and your apps together. DsnakesOS packages are signed, and a PC refuses packages without the right signature. The signed updates for DsnakesOS itself are not switched on yet in the alpha.

## Testing

Every change is checked automatically. Every image is started and installed in a virtual machine before it goes online.

## Not there yet

- ARM processors
- a stable release: this is an alpha
