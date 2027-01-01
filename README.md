# Sega Rally 2006 Recomp

## Quick play on Windows

On Windows, select **Skip this screen next time** to reuse the current disc when opening the portable EXE. Keep the disc image available. Hold **Shift** while opening the EXE to change settings or choose another disc. If the file moves, the picker opens again. Explicit launch arguments and managed launches keep their usual behavior.

## Changes in v1.0.6

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v1.0.6)

**No more compiling while you drive.** The game moves its graphics work through many small programs. Until now many of them were compiled only when the game first needed them, often in the middle of a race. Setup now finds them on your disc and compiles them beforehand, 799 on the Japanese disc used for the tests. That takes a few minutes more. If setup cannot prepare every program, it says so and goes on, and the game compiles the rest while you play.

**A failed preparation no longer holds up every start.** If the step that plays the start of the game unseen failed or was interrupted, the game tried it again before every start, for up to 20 minutes. Now it starts at once and compiles the rest while you play. Running the setup again repeats the step. Starts from RecompLauncher were not affected.

**A clearer picture at every resolution.** The game draws two kinds of pictures in turn, and every second one sits half a line lower. The window laid them on top of each other at the same height, so edges and letters were double, even at 6x. What moved was visible twice. Now each picture sits where it belongs, and only what stands still is mixed.

**Auto keeps its higher resolution through the first minutes.** While programs are being compiled, the game is slow for another reason than the graphics card. **Auto (2x to 1x)** took that for a slow card, went down to 1x and stayed there until you closed the game. Such moments no longer count.

**The log says what a slow second was spent on.** If the game still stutters, please send the log from the `logs` folder. It names the disc, the graphics card, the compiler or the processor for each slow second.

**Display settings in the game.** Press **F1** and choose **Display settings**: full screen, window size, VSync, less input lag and a line with the speed. Your choice is kept in `keys.ini`. A choice in RecompLauncher or on the command line wins, and its line in the menu is then locked. Less input lag needs a computer with some speed to spare.

**On Windows, setup says how far a download is.** It shows the megabytes every five seconds, names the check of the build tools and says at the start how long the first setup usually takes. A slow connection looked like a program that hangs.

**Setup works in folders with square brackets,** such as `Games [PS2]`. It used to stop because it found no compiler.

**On Linux and macOS, closing the game now ends its compilers too.** The game translates some code while you play. If you closed it at such a moment, the compilers went on for a while and slowed down the computer.

**On Linux, setup deletes the old build tools** once the new ones are in place. They used to stay, about 1.5 GB each time setup had to install them again, for example after you moved the data folder.

Setup builds the game once more after this update, so keep the disc image at hand. Your memory card, keys and settings stay.

### Release v1.0.6

Published on 1 January 2027 from `17188c2`, built in [run 53144947977](https://github.com/PipeKnight/sega-rally-2006/actions/runs/53144947977). The commits after it are not part of this version.

Checked with the finished files and the Japanese disc `SLPM-66212`, on Linux with an NVIDIA card (RTX 4000 SFF Ada):

- [x] Checksums, and the contents of the Linux and macOS packages and of the EXE against the commit.
- [x] Setup from an empty folder: 799 vector programs, no place left out. The update from the public v1.0.5: memory card and keys stayed as they were, and two starts after it.
- [x] The recorded race and a restart with the saved card: all 366 compared pictures and the whole sound are identical to v1.0.5.
- [x] Pictures of the real window at 4x and 6x, while driving, without and with the new picture: what moves is no longer visible twice.
- [x] The pictures and the sound of the race up to picture 15,600 against an earlier test build of this version: all 312 compared pictures and the sound are identical.
- [x] The same race with only the new search for graphics programs: nothing was left to compile on the way.
- [x] Auto, in TOCA Race Driver 3 with the same change: from a cold start it stayed at 2x until the compiling was over, where the old version went down to 1x at once.
- [x] All 35 choices of the launcher settings on the graphics card, a quick save from v1.0.5, the preparation of the graphics card, and a second start while the game runs: it is refused, and the first game goes on.
- [x] F1 with real keys, the controller and wheel tests, and closing the game while it compiles: gone after 0.4 seconds on the graphics card, all compilers ended.
- [x] The finished EXE under Wine: its version, its disc check with the right disc and a wrong one, and the begin of the setup. A stand-in took the place of the game.
- [ ] The speed of the clearer picture on a weak graphics card.
- [ ] The whole setup and the game on a real Windows PC, a Steam Deck and a Mac.
- [ ] AMD and Intel graphics cards, real controllers and wheels.

## Changes in v1.0.5

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v1.0.5)

**Setup works with an EXE from the browser.** Windows marks files that a browser saved. With such an EXE the setup stopped at the build tools with a message about a "network location". This affected v0.1.23 to v1.0.4. It works now, and you do not need to unblock the file.

**A virus scanner no longer ends the setup** when it looks at new build tools for a moment. Setup tries for up to ten seconds to put them in place.

**A second start no longer takes the memory card away.** Whoever started the game again while it was already running got a second window. That window had no memory card, so nothing played there could be saved. Now the second start says that the game is already running.

**Setup shows how far it is in its last long step.** It plays the start of the game unseen and stood at 90 % the whole time. Now it names the picture it has reached.

**On Windows, ending the program ends everything with it.** Whoever ended only the EXE in the Task Manager left the setup or the game running in the background. Now they end together with it.

Setup does not build the game again after an update from v1.0.4. Your memory card, keys and settings stay.

### Release v1.0.5

Published on 31 December 2026 from `6d02625`, built in [run 52644397896](https://github.com/PipeKnight/sega-rally-2006/actions/runs/52644397896). The commits after it are not part of this version.

Checked with the finished files and the Japanese disc `SLPM-66212`, on Linux with an NVIDIA card:

- [x] Checksums, and the contents of all packages against the commit.
- [x] The whole setup into an empty folder, and two starts.
- [x] The update from v1.0.4: it does not build the game again. Memory card and keys stayed as they were, a quick save from v1.0.4 still loads, and 4 of 4 pictures are the same as in v1.0.4.
- [x] A second start while the game runs: it is refused, the first game goes on and its memory card stays as it was.
- [x] The finished EXE under Wine: its version, its disc check with the right disc and a wrong one, and the begin of the setup. A stand-in took the place of the game.
- [x] The finished EXE, marked as a file from a browser, on Windows on GitHub with a made-up disc: the setup gets as far as the compiler, with `--prepare` and by double-click.
- [ ] A race, the sound, the choices of the launcher settings and the preparation of the graphics card. They were checked in v1.0.4, and the game is the same.
- [ ] The whole setup and the game on a real Windows PC, a Steam Deck and a Mac.
- [ ] AMD and Intel graphics cards, real controllers and wheels.

## Changes in v1.0.4

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v1.0.4)

**The game starts from RecompLauncher on every Windows PC.** On some it stopped after a finished setup with "Windows direct launch failed. [WinError 50] The request is not supported". The mistake was in this program, not in RecompLauncher: it closed its console and still handed on the input of it, which Windows can refuse. The game does not use that input any more.

**An interrupted setup now recovers.** If setup was closed while it unpacked the graphics library, half of the library stayed behind. Every later setup took it for complete, and the game could not be built. Setup now unpacks each library into a temporary folder and moves it into place only when it is complete. It also replaces a half-unpacked library that an earlier version left behind. I tested this on a real Windows with my Tokyo Xtreme Racer Drift 2 port, which has the same setup.

**Setup shows what it is doing.** The progress used to stay at one number while the game was built. Now each build tool, each library and the steps of the build have their own line. The first setup can still take long on a slow processor.

**Setup asks less of small computers.** It starts at most one compiler for each thread of the processor, and fewer when there is little memory. Before, it started up to eight on most computers. Set `PS2_JOBS` to choose the number yourself on Linux.

**Setup keeps the three libraries it downloads** in `cache/setup/downloads`, so a later update does not load them again. It checks them each time before it uses them.

**The game starts without a usable sound driver.** It used to quit at once. Now it plays without sound and says so in the log. Without sound, the game keeps its own speed. Both parts come from my Battle Gear 3 port.

**An incomplete disc image** is now refused at the start of setup, for example after an interrupted copy.

Setup builds the game once more after this update, so keep the disc image at hand. Your memory card, keys and settings stay.

### Release v1.0.4

Published on 29 December 2026 from `5552d37`, built in [run 52519277273](https://github.com/PipeKnight/sega-rally-2006/actions/runs/52519277273). The commits after it are not part of this version.

Checked with the finished files and the Japanese disc `SLPM-66212`, on Linux with an NVIDIA card:

- [x] Checksums, and the contents of the packages against the commit.
- [x] The update from v1.0.3: memory card and keys stayed as they were, and a quick save from v1.0.3 still loads.
- [x] The whole setup, a start, the preparation of the graphics card and a start with each of the 35 choices of the launcher settings.
- [x] One arcade race against 14 cars up to the result: 312 of 312 pictures and the sound are the same as in v1.0.3. The program only held the throttle and ran out of time.
- [x] The game's data on an empty memory card, and a restart with it: 54 of 54 pictures and the sound are the same too.
- [x] The finished EXE under Wine: its disc check with the right disc and a wrong one, and the begin of the setup.
- [x] The start with an input as broken as on the affected PCs, on Windows on GitHub. A small program stood in for the game.
- [ ] Whether the game saves a new best time. It does not save a race that you do not finish.
- [ ] The whole setup and the game on a real Windows PC, a Steam Deck and a Mac.
- [ ] AMD and Intel graphics cards, real controllers and wheels.

## Changes in v1.0.3

On Windows, if Direct3D 12 falls back to the older FXC shader compiler, startup now skips shaders for unused resolutions. The first manual switch to a different scale can take longer. Auto keeps its fast return to 1×. DXC, Vulkan and Metal keep their existing behavior.

## Changes in v1.0.2

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v1.0.2)

**On Linux with an NVIDIA card,** the game could suddenly drop to a few pictures a second and stay there until you closed it. It could also happen during setup, which then gave up preparing the opening. The game now notices this within a fraction of a second and goes on at its normal speed. This fix comes from my Battle Gear 3 port.

**On Windows,** the last line of the setup now says when the opening could not be prepared in time. The game then compiles that part while you play.

Setup builds the game once more after this update, so keep the disc image at hand. Your memory card, keys and settings stay.

## Changes in v1.0.1

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v1.0.1)

On Apple Silicon, the new macOS ZIP puts the RecompLauncher profile next to the app. It tells the launcher which app to open for setup and play, so it can find the memory cards in the managed data folder. The DMG remains available for standalone installs. Existing save filenames and locations are unchanged.

The renderer can now queue small depth reads as the camera moves, reducing the need to wait for a new page.

## Changes in v1.0.0

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v1.0.0) · [release notes](docs/RELEASE-1.0.0.md)

The keyboard is now made for driving. W and S are throttle and brake, A and D or the left and right arrow keys steer, and Q and E change gear. The brake is no longer on the mouse. If you have changed any keys, yours stay; otherwise the new ones replace the old ones at the next start.

For five seconds at the start the game says **F1: menu and quit**.

Controllers that the game does not know by their model now work. Many get their button layout from the community's list. One that is not on the list joins when you press a button on it. If its buttons are in the wrong places, swap them under **F1 → Change keys → Gamepad buttons**.

A controller that comes back after an empty battery or a loose cable belongs to the same player as before. A message says whose controller is gone or back. The last line under Gamepad buttons, Controllers, lets the players swap.

On Linux without a window manager, full screen now fills the screen.

Setup now also lets the graphics driver compile the game's shaders, so the first start no longer waits for them behind a black window. Setup takes a little longer for it.

On a PC without a graphics card that supports Direct3D 12 or Vulkan, Windows offers only a stand-in driver of its own, and the start could crash in it. The game now leaves that driver alone: the processor draws the picture, and a note on the screen names the cause. That is usually too slow to play, so a card with Direct3D 12 or Vulkan (Metal on a Mac) is still needed.

If the opening cannot be prepared during setup, for example on a slow PC, setup now says so. The game then compiles that part while you play, as before.

Setup builds each version in a folder of its own and removes the ones of older versions when the new one is ready. Updates no longer pile up on the disk, and an update can no longer fail over the files of the version before. If the new build fails, the old files are still there. Your disc and saves are not in these folders.

When the game is too slow, the log now says how busy the processor was and how long the game waited for the graphics card.

Setup runs once more after this update. Your disc and saves stay in place.

## Changes in v0.1.25

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.25)

Version 0.1.24 was withdrawn before anyone downloaded it.

**Linux:** If RecompLauncher stopped with "Linux tools are missing, outdated or damaged" after a complete setup, this update repairs the installation by itself during its setup, and your memory card stays as it is.

Setup on Linux now also works on systems without `ar` and the other binutils programs, such as SteamOS. When you open the game without RecompLauncher, the disc can also be chosen with KDE's file dialog.

When RecompLauncher starts the game on Windows, no empty console window stays beside it any more. The console can still flash for a moment at the start. The launcher profile now also says that **Play** opens the game directly.

After a save, the copy of the memory card is prepared over several frames instead of all at once. This is meant to shorten the pause that can follow a save.

The Windows, Linux and macOS packages now carry the same icon as the Quiver page.

Setup runs once more after this update. Your disc and saves stay in place.

## Changes in v0.1.23

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.23)

Windows now checks the installed build tools before use. If direct launch detects damage, run setup again to restore the affected tools from verified archives. The portable Linux SDK now checks installed files and compiler wrappers. Run `--prepare` once after updating to refresh an older SDK. Your disc and saves stay in place.

## Changes in v0.1.22

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.22)

Sega Rally can copy depth data directly during eligible synchronous transfers, reducing work on the CPU. Arcade performance still varies by scene.

The audio queue can now keep playing through a brief stall even when the game is already below full speed. This reduces short gaps in the sound. Sustained slowdowns can still interrupt playback.

Edge smoothing takes the output pixel footprint into account when reducing the image size.

On Windows, choose **Skip this screen next time** in the portable disc picker. Hold **Shift** when opening the EXE to change settings or select another disc. If the image moves, the picker opens again.

## Changes in v0.1.21

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.21)

The runtime now handles common linear transfers and repeated row fills more efficiently. New optional audio diagnostics distinguish inactive voices from voices running at zero register volume. These changes do not guarantee higher frame rates. The standalone Windows disc picker now remembers fullscreen or windowed mode and the race camera, 16:9 request or original 4:3 setting. A standalone play launch with --disc uses these preferences, initially fullscreen with a wide race camera. Explicit display flags override the defaults. Managed and direct launches keep their own settings.

## Changes in v0.1.20

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.20)

At 2× and higher, small indexed HUD sprites that shrink their source textures can keep fine strokes inside each pixel. This does not replace the original fonts. Native-scale GPU readback now shares a submission with preceding draws when possible. The desktop runtime also gains stereo voice diagnostics. Manual resolution changes can reuse shader pipelines at 1× through 4×. The VU0 compiler now handles more local subroutine calls. I completed African Round at 1× on an i7-12700 and RTX 4070. Two uncaptured replays averaged 59.2 and 50.6 FPS over the timed race. Frame pacing still varies under load.

## Changes in v0.1.19

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.19)

Arcade now submits groups of smaller draw batches earlier on the existing NVIDIA 1× path. This shortens waits for depth reads without reusing stale data. In two short four-core Low Spec runs the opening grid averaged 48.6–49.0 FPS. Heavy traffic can still slow the game and stretch audio. Tested on Windows with SLPM-66212. Other disc revisions and handheld performance remain unverified.

## Changes in v0.1.18

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.18)

Windows Low Spec now prefers the Direct3D 11 display driver for automatic SDL output on four or more available CPU threads. Vulkan still renders the game. In a short four-core Arcade test the slowest seconds improved from 29–31 to 36–37 FPS. Average speed changed little. Heavy traffic can still slow the game and stretch audio. Explicit driver and presentation choices remain available.

## Changes in v0.1.17

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.17)

Choose 6× Ultra or 8× Extreme for higher internal resolution. The new road and mip filtering options help tune texture detail at a distance. The renderer checks GPU limits, warms up shaders and can return to 1× if a high scale fails. Windows setup also checks and repairs cached launcher files. Setup warms up the moving Arcade grid. Windows Vulkan Low Spec can overlap graphics submission with game work. Automatic Windows presentation can retry with Direct3D 11 after a long legacy SDL display stall.

## Changes in v0.1.16

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.16)

On Windows, Low Spec now uses SDL presentation from the first launch with Vulkan to avoid long waits inside the Vulkan display call. Under Window presentation, choose Automatic for this behavior or Standard to force direct output. Short interruptions during a race are less likely to cut out the sound. Windows launch reports now show brief drops in refresh rate and how long audio playback needed tempo correction. With optional hitch tracing enabled, the report separates event polling, graphics submission and presentation delays. Linux and macOS now prepare a separate copy of the runtime sources per revision so setup can reuse a previous installation without applying overlapping patches twice.

## Changes in v0.1.15

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.15)

Windows setup and direct play now restore a missing libwinpthread-1.dll from the local toolchain for runners built with RetroAchievements. The repair retries brief file locks. Diagnostic logs capture graphics stalls and audio interruptions. Keep your existing data folder and saves when updating. At 1x on Windows with three or four logical processors available, the game now runs vector work without a separate VU thread. This was already enabled for one and two processors.

## Changes in v0.1.14

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.14)

Windows setup now handles square brackets in player data paths. On systems limited to one or two logical processors, native 1x runs without a dedicated VU worker. After a long Vulkan display stall, the next native-scale Windows launch can use SDL presentation automatically. To select it immediately, choose **Window presentation > SDL compatibility**. [Recovery and test details](https://github.com/PipeKnight/sega-rally-2006/blob/v0.1.14/docs/arcade-cpu.md).

## Changes in v0.1.13

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.13)

On Windows with NVIDIA Vulkan at 1x, the renderer now overlaps repeated slow 8 KiB graphics readbacks with other work. This applies automatically, including in Low Spec. Other GPUs and higher scales keep their existing settings. [Test and opt-out](https://github.com/PipeKnight/sega-rally-2006/blob/v0.1.13/docs/graphics-scheduling.md).

## Changes in v0.1.12

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.12)

Press **F10** in the game window to sign in to RetroAchievements in Casual mode. **Shift+F10** signs out. Use an in-game memory card to continue. Loading a save state disables achievements until restart. The client is optional and requires a recognized disc and an active set. [Setup and limitations](https://github.com/PipeKnight/sega-rally-2006/blob/v0.1.12/docs/retroachievements.md).

Low Spec and state restores now finish mipmap shader compilation before the first frame to avoid an in-race stall. Startup can take longer.

Windows setup handles longer installation paths.

Windows continues to prefer Vulkan with Direct3D 12 as a fallback. At a fixed 4× scale the audio buffer waits for 75 ms of sound at startup and after a dropout. Normal playback keeps its previous target.

## Changes in v0.1.11

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.11)

The runtime compiler now receives the camera header when a new part of the game loads. This prevents a missing `ps2/wide.hpp` error that could stop a race even with the standard camera. Run setup again after updating to rebuild the runner. Keep your saves.

Open **F1 → Change keys → Gamepad buttons** to swap any two face buttons, shoulder buttons or stick clicks. The layout is saved across restarts. The quick menu keeps its original controls so you can always undo a swap. Classic and Racing Triggers both support the new layout. Analog pressure now rounds to the nearest byte. Full trigger travel now reaches 255 on the tested SDL controller.

Windows setup now recovers from interrupted extraction of the runtime sources.

## Changes in v0.1.10

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.10)

Open **F1 → Change keys → Gamepad buttons** to swap any two face buttons, shoulder buttons or stick clicks. The layout is saved across restarts. The quick menu keeps its original controls so you can always undo a swap. Classic and Racing Triggers both support the new layout. Analog pressure now rounds to the nearest byte. Full trigger travel now reaches 255 on the tested SDL controller.

Windows setup now recovers from interrupted extraction of the runtime sources.

## Perspective texture filtering

Use Auto for dynamic scaling or Low Spec for reduced GPU load. For a fixed scale, choose 1× through 4×, **6× Ultra** (--render-scale 6) or **8× Extreme** (--render-scale 8). The last two are session-only in the F1 menu. They reserve 576 MiB and 1024 MiB respectively for scale-dependent buffers, in addition to normal graphics memory. If the device rejects that reservation, the game starts at 1× or keeps the previous scale during play. A successful allocation does not guarantee full speed. Try 4× if the game clock slows down.

Starting at 6× or 8× prepares both high-scale shader sets and a return to 1× when the device supports them. Set `PS2_PREWARM_ULTRA=0` to prepare only the selected scale for a shorter startup. Set `PS2_PREWARM_ULTRA=1` to prepare both high scales when starting at a fixed 1×–4×. Live switches can still pause during graphics memory transfers.

If the graphics driver rejects a built-in shader during validation, the game skips further attempts at that scale until you restart. A failed memory allocation can be retried in the same session.

In builds made from this checkout, try `--road-filter 2` or `--road-filter 4` to sample distant road textures along their projected major axis. Use `--road-filter off` to restore original sampling. These options work independently of internal resolution. They can affect other perspective textures and increase GPU load. The default is off.

Use `--mip-filter guest` for the game's own mip settings, `base` for level zero or `blend` to interpolate existing levels. The last option has no effect on a surface with only a base texture.

## Changes in v0.1.9

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.9)

Choose **Low Spec (1x, fewer workers)** or **Low Spec (1x, single core)** under Internal resolution. On Windows and Linux you can also use `--render-scale low-spec` or `--render-scale low-spec-single`. Both limit background work and default to a 640 x 480 window unless you choose another size or fullscreen. Game effects and timing stay enabled. Compare with Native 1x on the same course. The single-core option combines drawing and game logic on one thread. Use it only if it improves frame times on your computer.

## Changes in v0.1.8

[Release files](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.8)

Download the Windows portable EXE or Easy Setup ZIP, Linux x64 AppImage or tarball, or the new macOS 15+ Apple Silicon DMG. Each package prepares the game from your own PS2 ISO.

Linux packages target x86-64. SteamOS gameplay is unverified. On macOS, install the Xcode command line tools and Homebrew under /opt/homebrew, then run `brew install bash coreutils gnu-sed cmake ninja sdl2 pkgconf python`. The app uses ad hoc signing without Apple notarization. CI checks the mounted app and launcher. A full race and save reload on a Mac still need testing.

## Changes in v0.1.7

Fix a VU1 compiler error in the previous release. Ordinary vector multiplies could emit two results with the same variable name, forcing the runtime to interpret the program. The exact SIMD path now runs only for instructions that request it. Install this build and let setup finish before playing.

## Changes in v0.1.6

The quick menu preserves buffered audio. The keyboard guide now shows the correct PS2 button labels. SDL presentation now overlaps drawing and downloads at high render scales. At 3x and 4x, eligible interlaced frames transfer half as many bytes while preserving every output row. The translator now uses exact integer SIMD for common VU0 multiplies. The renderer can also start work earlier after slow FIFO reads on NVIDIA Direct3D 12 at 1x.

## Changes in v0.1.5

Windows setup retries a failed tar extraction of portable tools with .NET. A native build failure now saves the first detected error and up to 100 recent lines in logs/last-build-error.txt under your data folder. Remove personal paths before sharing it.

The window title now shows the guest refresh target. Windows launcher reports group measured refresh rates by internal render size. A refresh can repeat an animation frame.

## Checking FPS and internal resolution

In windowed mode, compare fixed 1x and 2x on the same stretch of road.
The title shows the measured guest refresh rate and its 50 or 60 Hz target.
A refresh can repeat a picture. Use the rendered dimensions to check internal
resolution separately from the window size.

After a Windows session, look for a `[report]` line in the launcher output.
For example, `refresh-2x=1024x896/59.9of60Hz/n=12` means a median of 59.9
refreshes per second across 12 samples at that render size. Sampling skips
startup, the F1 menu and scale transitions. For long logs only the beginning
and end are read. Missing samples do not imply a zero frame rate.

## Wide race camera

Choose **Picture format → Wide race camera (fit window)** in RecompLauncher or run the EXE with `--wide-camera --fullscreen`. For a window try `--wide-camera --window-size 1680x720`. Run setup again before using `--direct`.

This option expands the horizontal field of view to fit the window up to 32:9. The original vertical framing is preserved. The HUD stays near the center. Render scale and frame timing are independent. The default 4:3 mode and the old `--widescreen` request are still available.

I compared a race camera at 21:9 with the same scene at 4:3 on Windows. Menus, replays, other cameras and other disc editions may differ. Objects near the edges can appear late if the game culls them. Use 4:3 to restore the original framing.

## Window presentation

On Windows, **Automatic** uses SDL from the first launch of either Low Spec mode with the default Vulkan backend. This avoids a long wait inside Vulkan presentation on affected PCs. At native 1× outside Low Spec it switches to SDL after a previous Vulkan stall. **Standard** explicitly disables this automatic choice. A forced Direct3D 12 backend keeps its existing behavior.

If the first few frames stall on Windows, try **Window presentation → SDL compatibility** in RecompLauncher or launch with `--presentation sdl`. The GPU still renders the game. SDL handles the final window copy, which can add overhead. Compare the same section at 1× first. Choose **Standard** or `--presentation standard` to return to direct presentation.

Use `--vsync auto` for the default, `--vsync on` to request synchronization or `--vsync off` to request immediate output. The display driver may override the request. This setting preserves the original game speed.

## Other changes in v0.1.4

The runner now writes a snapshot of the memory card in the background after 50 quiet frames. Normal exit waits for pending saves. Existing card files and backups keep their format. Set `PS2_CARD_TIMING=1` to log validation, backup and replacement times.

Open **F1 → Reset picture filters** and confirm the reset to restore the default picture look and text filter. The picture look changes immediately. The text filter takes effect on restart. Launch overrides, resolution, fullscreen mode and controller bindings stay in place.

If loud sounds crackle, try **F1 → Mix headroom**. Start with 3 dB and raise it to 6, 9 or 12 dB if needed. Higher values make the whole mix quieter so peaks have more room before clipping. The change takes effect on resume and is saved as `mix_headroom_db` in `keys.ini`. Choose 0 dB for original volume. This setting cannot restore distortion in the original recording or prevent stalls.

The audio player can slow down sooner when a frame blocks sound production. It shortens the search for matching audio samples when the buffer is nearly empty and reduces the extra latency after a stall. This helps with brief interruptions. A long graphics or disk stall can still cause silence.

## Changes in v0.1.3

Auto Scale starts at 2x and can switch to 1x during play. The renderer prepares the 1x shaders at startup to reduce pauses. The F1 menu applies the final resolution choice when you finish adjusting it. Windows tries Vulkan first and falls back to Direct3D 12 when available.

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

## Checking the render size

After rebuilding the Windows runner from this source, check the window title during gameplay. The GPU path shows the active multiplier and the size of the image it generates before fitting it to the window. For example, `2x 1024x896` means the game supplied a 512 by 448 picture. The title samples the renderer about once a second. A brief transition can occur between samples.

The window dimensions, the picture aspect ratio and the internal render scale are independent. Changing the output size alone cannot widen the camera view. When reporting a display issue, include the title reading, the scene and whether you used Auto. Remove personal paths before sharing logs.

## Automatic render scale

Select **Auto (2x to 1x)** under render scale or pass `--render-scale auto` after preparing the updated runner. The GPU renderer starts at 2x and compiles the 1x shaders before gameplay. Startup takes longer. The output window and aspect ratio stay unchanged.

If the median refresh interval exceeds the original timing budget by more than 3% for two consecutive one-second windows, the renderer requests 1x for the rest of the session. A pause or interval above 100 ms resets the measurement. The test covers menus as well as racing. It measures timing, so CPU or storage delays can influence the decision. A lower scale cannot fix those delays.

Auto never writes the fallback into `keys.ini`. Choosing a resolution in F1 returns to manual control when you close the menu. Only the final choice takes effect. The first use of a new manual scale may still take time to compile shaders. Restart with Auto to try 2x again. For a fixed scale use `--render-scale 1` or `--render-scale 2`. This option does not change the default. The game may draw some HUD elements at a different internal resolution after the switch.

## VSync

Use the launcher setting or pass `--vsync auto`, `--vsync on` or `--vsync off`. Auto keeps the backend default. On requests FIFO presentation and Off requests Immediate, which can tear. If the surface does not offer a requested mode, the renderer logs the fallback. This setting leaves the game clock and sound pacing alone.

## Controls and display

Classic is the default. The optional --controller-layout racing-triggers maps RT to Cross and LT to Square with analog pressure on compatible controllers. Both face buttons remain available. Game settings determine whether these actions control throttle and brakes. Use --widescreen to request a 16:9 picture or --window-size 3840x2160 to change the output size independently of rendering resolution.

## Build

The [release workflow](.github/workflows/release-packages.yml) verifies the upstream archive and builds the Windows EXE, Easy Setup ZIP, Linux AppImage and tarball. Only the player's local setup step needs a disc.

## Windows presentation

The Windows renderer tries Vulkan first, then Direct3D 12. Set `PS2_GPU_BACKEND=dx12` to choose Direct3D 12 explicitly. A forced API disables automatic fallback. At 2x and above, the standard renderer also prepares native programs during startup for the first switch to 1x. This moves compilation out of the race. Other manual scale changes can still compile shaders when the menu closes.

## Low Spec settings

See [Low Spec and single-core settings](docs/low-spec.md) for the two optional CPU profiles and a comparison procedure.

## Gamepad button swaps

Open **F1 → Change keys → Gamepad buttons**. On a controller, hold Select (Back) and press Start to open the quick menu. Use the D-pad to highlight a physical button, press the bottom face button to select it, then do the same for the second button. The two PS2 actions trade places. For example, swapping Bottom and Right moves Cross to the right face button and Circle to the bottom one.

The right face button or Esc cancels an unfinished swap. **Restore gamepad buttons** asks for confirmation. The quick menu always uses the original controls, even if you swap Cross and Circle. The game's own menus use your swapped buttons.

The four face buttons, both shoulders and both stick clicks share one layout across both ports. The game stores the layout as `pad_buttons` in `keys.ini`. Keyboard bindings, wheel calibration, analog triggers, Start, Select, D-pad and stick axes stay independent. The classic and racing trigger presets still work. With racing triggers, pressing the newly assigned Cross or Square overrides the corresponding partial trigger until you release the digital button.

### Windows setup recovery

Setup checks the pinned backend archive before unpacking it in a temporary directory. If Windows tar fails, setup retries with .NET. A previously interrupted backend missing required files is moved aside as `incomplete-*` in the same setup folder once the replacement is ready. This recovery leaves your game image and saves in place.

The folder of the patched sources is named after the archive and all patches, `backend-` on Windows, `linux-backend-` and `mac-backend-` with twelve digits. Setup removes other folders with such a name once the new build is ready. Under a link it touches nothing.

[RetroAchievements sign-in and race startup](docs/retroachievements.md)

The button layouts of controllers that SDL does not know come from the community's [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged, under the [zlib licence](third_party/gamecontrollerdb/LICENSE).

How the console finds the smaller levels of a texture (`mip-addresses`) was measured by TellowKrinkle, F0bes and refractionpcsx2 in [a PCSX2 discussion](https://github.com/PCSX2/pcsx2/discussions/5604). The patch follows their findings and contains no code from PCSX2.
