# Acceptance checklist

- [x] Verify the archive and read the Japanese PS2 boot configuration and data layout.
- [ ] Build the runner from a clean setup directory. Check boot, video, audio and stage loading.
- [x] Test partial and full trigger pressure, release and simultaneous digital input in the pad backend.
- [ ] Verify acceleration and braking in game with classic controls and racing triggers.
- [ ] Finish a stage with a classified result and reload the saved progress after quitting.
- [ ] Compare cold and warm runs at 1x and 2x, including frame stalls.
- [ ] Check the portable EXE, Easy Setup ZIP, AppImage and tarball. Exclude all disc content and saves.
- [ ] Publish verified builds and submit the release to RecompLauncher.

## Windows reference run

The SLPM-66212 v1.00 disc produced 145 translation units. The EXE extracted from the Easy Setup ZIP recognized the Japanese disc and rejected the R: Racing Evolution disc. The test reused the local toolchain. The [first packaging check](https://github.com/PipeKnight/sega-rally-2006/actions/runs/49256484692) passed on Windows and Linux including provenance attestation. Packaging tests do not run the game.

On Windows, the virtual SDL controller passed 62 classic and 64 racing checks on the pinned backend. With a blank test card, the game created a PLAYER profile. A new process loaded that card and skipped the creation prompts. Arcade Series 1 loaded the African round in the Subaru Impreza with automatic transmission. The profile test covers initial system data only. It does not establish that race results survive a restart.
