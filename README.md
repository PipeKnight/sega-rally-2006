# Sega Rally 2006 Recomp

> **Development build.** Acceptance testing is in progress. The reference disc is SLPM-66212 version 1.00. Other editions are unverified.

This launcher builds a native executable from your own PlayStation 2 DVD image using [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp/tree/157e1781de61c1b338986a8f6350024838c048f1). It keeps the original game data on your disc. No game code, assets or memory cards are distributed.

See the [acceptance checklist](PLAN.md) for what has actually been tested. Identification checks SYSTEM.CNF, a PS2 executable and the game files. A recognized serial alone does not establish playability.

## Windows

Use the portable EXE or the Easy Setup ZIP in RecompLauncher. First setup downloads build tools and compiles locally. Use a writable directory and keep it when updating.

```powershell
.\SegaRally2006Recomp-Windows-x64.exe --prepare --disc 'C:\Games\disc.iso'
.\SegaRally2006Recomp-Windows-x64.exe --direct --disc 'C:\Games\disc.iso' --render-scale 1
```

The default data folder is SegaRally2006RecompData next to the executable. Use --data-dir to choose a different location. Back up the .ps2 files before moving your saves. Use the same data and setup directories for preparation and play.

## Controls and display

Classic is the default. The optional --controller-layout racing-triggers maps RT to Cross and LT to Square with analog pressure on compatible controllers. Both face buttons remain available. Game settings determine whether these actions control throttle and brakes. Use --widescreen to request a 16:9 picture or --window-size 3840x2160 to change the output size independently of rendering resolution.

## Build

The [release workflow](.github/workflows/release-packages.yml) verifies the upstream archive and builds the Windows EXE, Easy Setup ZIP, Linux AppImage and tarball. Only the player's local setup step needs a disc.
