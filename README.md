# Sega Rally 2006 Recomp

## Changes in v0.1.2

Setup checks the cached libraries again after a failed repair, including empty files. A manual graphics backend choice also applies to the preparation run. Choose **Wheel and pedals** in the controller layout and press F6 to calibrate. To choose a window size independently of internal resolution, try `--window-size 2560x1440` or `--window-size 3440x1440`. The original aspect ratio is preserved on ultrawide monitors. Prepare once after upgrading to rebuild the local runner. Motor output remains off by default. Virtual input and command tracing do not verify physical feedback.

The reference disc is SLPM-66212 version 1.00. Other editions are unverified.

This launcher builds a native executable from your own PlayStation 2 DVD image using [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp/tree/157e1781de61c1b338986a8f6350024838c048f1). It keeps the original game data on your disc. No game code, assets or memory cards are distributed.

See the [acceptance checklist](PLAN.md) for what has actually been tested. Identification checks SYSTEM.CNF, a PS2 executable and the game files. A recognized serial alone does not establish playability.

## Steering wheel and pedals

Choose **Wheel and pedals** under Controller layout or launch with
`--controller-layout wheel`. Press **F6** in windowed mode and follow the title bar.
See the [calibration guide](docs/wheel.md) for separate USB pedals, shared axes and testing.

## Windows

Use the portable EXE or the Easy Setup ZIP in RecompLauncher. First setup downloads build tools and compiles locally. Use a writable directory and keep it when updating.

```powershell
.\SegaRally2006Recomp-Windows-x64.exe --prepare --disc 'C:\Games\disc.iso'
.\SegaRally2006Recomp-Windows-x64.exe --direct --disc 'C:\Games\disc.iso' --render-scale 1
```

The default data folder is SegaRally2006RecompData next to the executable. Use --data-dir to choose a different location. Back up the .ps2 files before moving your saves. Use the same data and setup directories for preparation and play.

## First race

On the Japanese DVD, select Yes with Left and Circle to create system data on a new card. Press Start to accept the default player name. Format only a new, empty card. After the title screen, move right to Arcade and press Cross to choose Series 1, the Impreza and automatic transmission.

Easy Setup runs the opening sequence on a temporary memory card to cache VU1 programs. Starting with v0.1.1, setup also compiles supported VU0 programs on your machine. Setup may take longer the first time. If the optional compilation fails, setup keeps the previous executable and reports a warning. The warm-up script is enabled only for the tested disc revision. A different revision still goes through normal disc inspection and live compilation. No ISO checksum is required. If the boot program changes, setup allocates a separate build directory. Repacked resources alone do not require a different runner.

## Controls and display

Classic is the default. The optional --controller-layout racing-triggers maps RT to Cross and LT to Square with analog pressure on compatible controllers. Both face buttons remain available. Game settings determine whether these actions control throttle and brakes. Use --widescreen to request a 16:9 picture or --window-size 3840x2160 to change the output size independently of rendering resolution.

## Build

The [release workflow](.github/workflows/release-packages.yml) verifies the upstream archive and builds the Windows EXE, Easy Setup ZIP, Linux AppImage and tarball. Only the player's local setup step needs a disc.
