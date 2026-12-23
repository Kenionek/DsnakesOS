# Using Windows programs

Double-click an `.exe` or `.msi` file, as you would on Windows. The first time takes about a minute, because Windows support is being prepared. DsnakesOS uses **Wine** for this. It is not Windows, but it understands most Windows programs.

## What to expect

| Kind of program | Chance that it works |
|---|---|
| Small tools and older programs | Very good |
| Games on Steam | Good, use Steam instead of Wine |
| Large programs, such as Photoshop | Mixed, depends on the version |
| Newest Microsoft Office | Poor. Use Office on the web, or LibreOffice |
| Programs with their own driver, such as VPN and RGB tools | Usually not |
| Games with strict anti-cheat | Usually not |
| Virus scanners and system cleaners | No, and you don't need them |

## It doesn't start

- Look the program up in the Wine database: Settings > Windows apps > Will my program work?
- Does it mention .NET, Visual C++ or DirectX? Add it in Settings > Windows apps > Extra parts.
- Try another Windows version in Settings > Windows apps > Windows version and graphics.
- See what it says: right-click the folder > Open Terminal Here, then type `wine NAME.exe`.
- Text or windows too small? Raise the dpi in the Graphics tab of the same settings window.

## When nothing helps

**WinBoat** runs a real Windows in a window. You'll find it in Settings > Windows apps > A real Windows inside a window. It needs about 32 GB of space, a reasonably fast PC and your own Windows licence. Games with anti-cheat don't work there either.

## Good to know

- Your Windows programs live in a hidden folder in your home folder. Settings > Windows apps > Your C: drive opens it.
- Windows programs can reach your own files. A Windows virus could damage those, so only open programs you trust.
- Everything broken? Settings > Windows apps > Start over puts it back to new.
