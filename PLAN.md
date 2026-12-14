# Acceptance checklist

- [x] Verify the archive and read the Japanese PS2 boot configuration and data layout.
- [ ] Build the runner from a clean setup directory. Check boot, video, audio and stage loading.
- [x] Test partial and full trigger pressure, release and simultaneous digital input in the pad backend.
- [ ] Verify acceleration and braking in game with classic controls and racing triggers.
- [x] Finish a stage with a classified result and reload the saved progress after quitting.
- [ ] Compare cold and warm runs at 1x and 2x, including frame stalls.
- [ ] Check the portable EXE, Easy Setup ZIP, AppImage and tarball. Exclude all disc content and saves.
- [ ] Publish verified builds and submit the release to RecompLauncher.

## Windows reference run

The SLPM-66212 v1.00 disc produced 145 translation units. The EXE extracted from the Easy Setup ZIP recognized the Japanese disc and rejected the R: Racing Evolution disc. The test reused the local toolchain. The [first packaging check](https://github.com/PipeKnight/sega-rally-2006/actions/runs/49256484692) passed on Windows and Linux including provenance attestation. Packaging tests do not run the game.

On Windows, the virtual SDL controller passed 62 classic and 64 racing checks on the pinned backend. With a blank test card, the game created a PLAYER profile. A new process loaded that card and skipped the creation prompts. Arcade Series 1 loaded the African round in the Subaru Impreza with automatic transmission. The profile test covers initial system data only. It does not establish that race results survive a restart.

## Setup and controls

The Windows Easy Setup run on SLPM-66212 v1.00 completed 11,200 fields. The initial EE translation took 15.2 seconds during setup. A fresh 2x process loaded that translation and 34 VU programs from nine libraries, then exited at its 600-field limit. Running the GitHub Actions ZIP from a directory with spaces identified the disc after setup released its exclusive lock. Its EXE matched the standalone download byte for byte.

At 2x, the SDL virtual controller sent RT at 254, released it, sent LT at 254, and then used RT at 127 and 254. The speedometer rose to 170 km/h and dropped to 60 km/h under braking. The captured mix included the engine, music and co-driver. The 15.17 seconds of audio took 238.51 seconds to produce during concurrent testing with stretching disabled. The sound device ran dry. Test real-time playback separately before making performance claims.

## Results and cold restart

Arcade Series 1, African Round, finished in 14th place in 1:22.256. The European stage started with the previous time in the total. The card received no writes between those two stages. Do not rely on resuming midway through an Arcade series.

In Time Attack, European Round stage 002 recorded 1:35.328 with the automatic Subaru Impreza. The result screen alone left the card unchanged. A replay of the last seconds from a local checkpoint reproduced that time. Confirm the player name, select Exit and wait for the main menu. The private card received 408 page writes. On a fresh boot with no checkpoint, the stage information panel displayed 1:35.328. No ghost was loaded for this test.
