# Acceptance checklist

## Windows and distribution

- [x] Inspect the reference PS2 disc by boot configuration, executable and data layout.
- [x] Build with the installed toolchain, prepare an empty runtime cache and launch a new process.
- [x] Check the opening, menus, race graphics, engine and music on Windows.
- [x] Test partial pressure, full pressure, release and simultaneous digital input in the pad backend.
- [x] Verify acceleration and braking with virtual SDL triggers and scripted classic Cross/Square input.
- [x] Finish a race and check persistent progress on a separate cold boot using the memory card.
- [x] Test first play after preparation at 1x and 2x and repeat both with a real audio device.
- [x] Verify Windows EXE and Easy Setup ZIP equivalence and check the Linux packaging workflow.
- [x] Run both v0.1.0 Linux packages under Ubuntu 24.04 WSL2 and inspect the local disc.
- [x] Publish [v0.1.0](https://github.com/PipeKnight/sega-rally-2006/releases/tag/v0.1.0) and submit it to RecompLauncher. The form acknowledged receipt on 14 December 2026. Catalog approval is separate.

## Remaining checks

- [ ] Repeat first-time installation on a machine without the toolchain.
- [ ] Play with a physical controller using both layouts.
- [ ] Test Linux AppImage and tarball gameplay on a real Linux desktop.

## Windows reference run

The SLPM-66212 v1.00 disc produced 145 translation units. The EXE extracted from the Easy Setup ZIP recognized the Japanese disc and rejected the R: Racing Evolution disc. The test reused the local toolchain. The [first packaging check](https://github.com/PipeKnight/sega-rally-2006/actions/runs/49256484692) passed on Windows and Linux including provenance attestation. Packaging tests do not run the game.

On Windows, the virtual SDL controller passed 62 classic and 64 racing checks on the pinned backend. With a blank test card, the game created a PLAYER profile. A new process loaded that card and skipped the creation prompts. Arcade Series 1 loaded the African round in the Subaru Impreza with automatic transmission. The profile test covers initial system data only. It does not establish that race results survive a restart.

## Setup and controls

The Windows Easy Setup run on SLPM-66212 v1.00 completed 11,200 fields. The initial EE translation took 15.2 seconds during setup. A fresh 2x process loaded that translation and 34 VU programs from nine libraries, then exited at its 600-field limit. Running the GitHub Actions ZIP from a directory with spaces identified the disc after setup released its exclusive lock. Its EXE matched the standalone download byte for byte.

At 2x, the SDL virtual controller sent RT at 254, released it, sent LT at 254, and then used RT at 127 and 254. The speedometer rose to 170 km/h and dropped to 60 km/h under braking. The captured mix included the engine, music and co-driver. The 15.17 seconds of audio took 238.51 seconds to produce during concurrent testing with stretching disabled. The sound device ran dry. See the separate real-time test below.

## Results and cold restart

Arcade Series 1, African Round, finished in 14th place in 1:22.256. The European stage started with the previous time in the total. The card received no writes between those two stages. Do not rely on resuming midway through an Arcade series.

In Time Attack, European Round stage 002 recorded 1:35.328 with the automatic Subaru Impreza. The result screen alone left the card unchanged. A replay of the last seconds from a local checkpoint reproduced that time. Confirm the player name, select Exit and wait for the main menu. The private card received 408 page writes. On a fresh boot with no checkpoint, the stage information panel displayed 1:35.328. No ghost was loaded for this test.

## Development build after v0.1.0

Windows Easy Setup started with an empty EE/VU cache and the existing compiler and native build directories. The warm-up used a temporary card. It compiled 41 VU0 programs and cached 34 VU1 programs. The 2x direct launch ran for 600 fields in a new process. The local recordings and resulting executable stay on the player's PC. Other disc revisions skip automated input and retain live compilation.

The graphics thread now fetches a 4 by 4 PSMZ24 transfer once for its three FIFO reads. This reduced the observed download waits from three to one per refresh. Across 65 fields, four frame captures, PCM audio and the final serialized state matched the original implementation byte for byte. Unsupported vector programs still use the interpreter.

### Windows timing on 14 December 2026

Host with Core i7-12700, GeForce RTX 4070, Direct3D 12 and a 48 kHz stereo WASAPI device. The normal sound stretcher was enabled. Each short run started a new process from the same in-race checkpoint, with the prepared cache and a scripted virtual controller. Frame capture was off during timing. All four runs had zero audio underruns and zero dropped samples. One interval on the 2x repeat exceeded 50 ms at refresh 6800. No other interval exceeded 50 ms.

| Render scale | Wall seconds for 12 s of audio | p95 ms | Max ms |
| --- | ---: | ---: | ---: |
| 1x | 12.03 | 18.05 | 23.39 |
| 2x | 11.91 | 16.73 | 21.71 |
| 1x repeat | 12.80 | 20.80 | 23.37 |
| 2x repeat | 12.12 | 17.64 | 64.90 |

The full 1x Arcade run started from boot. Across refreshes 4900 through 9750, the runner averaged 56.17 refreshes/s with a p95 of 20.43 ms and p99 of 21.82 ms. One interval exceeded 50 ms. It took 92.55 ms at refresh 9179 with an 85.3 ms present wait. No audio underrun was reported during the stage. The result screen showed 14th and 1:22.256 again. The process produced 190.19 seconds of sound in 195.69 seconds. Its sole underrun was 0.02 seconds at refresh 11401 immediately after the post-race diagnostic snapshot. No samples were dropped. The engine, music and English co-driver were audible.

In a separate 600-field check with scripted Cross and Square, speed rose from 90 to 170 km/h and dropped to zero. The VU0 verifier compared at least 7,830,000 calls with the interpreter and reported zero mismatches.

These are refresh timings on one host. Background load, frame capture and the sound driver varied between earlier runs. The tests do not isolate the speedup from compilation alone.

To reproduce the measurement, set PS2_FRAME_LOG to a new absolute file path before launching the prepared runner. Record one run per file. Keep the corresponding runner log and exit normally so the device counters are flushed. Run the following in the repository, adjusting the filenames and inclusive range for your session.

```powershell
python scripts/race_metrics.py frames.csv runner.log --first 4900 --last 9750
```

The audio summary covers the entire process. Check the reported underrun frames against menu transitions and diagnostic captures before attributing a dropout to racing.

The [development packaging check](https://github.com/PipeKnight/sega-rally-2006/actions/runs/49321868573) passed on Windows and Linux and generated provenance attestations. The submitted v0.1.0 downloads remain unchanged.
