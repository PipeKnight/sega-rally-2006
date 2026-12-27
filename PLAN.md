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

## Release v0.1.25

Published on 26 December 2026 from `0990ea5`, built in [run 52002305941](https://github.com/PipeKnight/sega-rally-2006/actions/runs/52002305941).

- [x] v0.1.23 on Linux, a complete setup without a compiler of the computer's own: both starts with `--direct` refused.
- [x] v0.1.25 over that folder, with only the programs that SteamOS has: the setup and two starts with `--direct`. A memory card in the folder stayed as it was.
- [x] Pictures of the opening from the same installation, looked at.
- [x] The update of the patched sources from the last five releases in Windows PowerShell, on GitHub, without a disc and without building the game.
- [x] The finished EXE under Wine: its files, its disc check with the right disc and a wrong one, and no console window beside a stand-in for the game.
- [ ] The whole setup and the game on a real Windows PC, a Steam Deck and a Mac.
- [ ] Whether the pauses after a save are shorter in this game.

## Launcher Features in RecompLauncher

RecompLauncher counts four features since December 2026. Results out of six in older notes use the previous scale.

On 26 December 2026 the Developer Hub showed 3 of 4 for this game with Easy Setup, Game Settings and Cloud Saves. Straight to Game was missing because the profile did not say what Play opens.

- [x] Start the released v0.1.23 packages with the launcher's own arguments and list every window. The Linux AppImage and the Windows EXE under Wine open the game without the disc picker. A small test window stood in for the compiled game. As a control, a normal start of the EXE showed the picker.
- [x] Add `"opens": "game"` to `start` in `recomplauncher.json` and cover it with a unit test.
- [x] Close the empty console window that stayed beside the game when RecompLauncher started the Windows EXE. It can still flash at the start. Messages and the exit code reach the launcher as before.
- [ ] Repeat the start in RecompLauncher on Windows and with the macOS package.
- [ ] Confirm 4 of 4 on the Hub card. RecompLauncher reads the profile inside the release; v0.1.25 is the first with the entry.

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

## Changes in v0.1.1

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

## Auto scale checkpoint on 15 December 2026

A local Direct3D 12 test runner on an RTX 4070 replayed the same virtual trigger inputs from an Arcade checkpoint. The measurements cover refreshes 6502 through 7219 inclusive. The test runner included the scale changes and used the existing local build without the later window-size and viewport logging patch. No memory card was mounted.

| Mode | Refreshes/s | p95 ms | Maximum ms | Audio underruns |
| --- | ---: | ---: | ---: | ---: |
| Fixed 1x baseline | 60.19 | 16.69 | 22.82 | 0 |
| Fixed 2x baseline | 54.54 | 22.07 | 25.25 | 0 |
| First Auto prototype | 49.90 | 20.11 | 1515.51 | 1 |
| Precompiled Auto | 57.67 | 20.45 | 41.31 | 0 |
| Precompiled Auto repeat | 57.31 | 20.02 | 39.35 | 0 |
| Fixed 2x control with slow disc read | 49.02 | 23.07 | 609.36 | 1 |

The original switch compiled nine shaders in 1474 ms. Both revised sessions logged reuse of native programs and a switch to 1x. The fixed 2x control recorded a 590 ms read of 16 sectors at frame 6811. Keep that outlier separate from shader compilation. This short run cannot establish the cause of the Windows v0.1.1 player report or predict performance on the player's PC. Check the full stage, loading screens, HUD, other adapters and the packaged build before closing the report.

### Arcade and player report follow-up

The Windows v0.1.1 report started at 3x from keys.ini. F1 selected 2x, 1x, 4x, 3x, 4x, 1x, 4x and 1x in one visit. The first three shader compilations took 2592, 1384 and 2997 ms. The two audio underrun notices appeared just after the two menu visits. The log lacks frame timing during racing. Only the final scale is now applied on menu close. The first selection of an uncached manual scale can still cause a compilation delay.

The full Arcade script requires a copy of the formatted QA card. Reject the empty-card test that stayed at the system data prompt with a median of 159 shapes. The checkpoint-only run ended in retirement. For this route, use `python scripts/race_metrics.py frames.csv runner.log --first 4900 --last 9750 --min-median-shapes 1000` to catch the prompt, then check the result screen. The shape threshold is specific to this route and cannot prove completion.

The two runs from boot used identical inputs, separate copies of the test card, automatic scale and the same test runner as above. Both reached 14th in African Round with 1:22.256, reused the prepared shaders and switched once to 1x. The table covers 4851 refreshes per run. Audio covers the entire process.

| Presentation | Refreshes/s | p95 ms | Maximum ms | Whole-session audio |
| --- | ---: | ---: | ---: | --- |
| Mailbox (default) | 55.83 | 21.22 | 106.84 | One 0.03 s gap at frame 5984 |
| Immediate (VSync off) | 54.76 | 21.58 | 34.94 | One 7.47 s gap before racing at frame 2848 |

The Mailbox run logged 95.6 ms in presentation near frame 5984. Immediate logged 7591.2 ms in presentation before the stage. One run per mode cannot establish a faster default. Retain the default, keep the performance report open and request a repeat on the reporting PC with a fixed 1x scale.

A separate test build opened F1 at refresh 6550, sent the eight scale steps and asserted the active scale stayed at 3x before closing. The log showed a single applied value and one switch to 1x. The final manual switch still compiled shaders for 1422 ms and produced one 1479.63 ms interval. Auto avoids that compilation for its own fallback by preparing 1x up front. Keep the report open.

### Windows presentation and native scale fallback, 2026-12-15

The same Arcade replay on an RTX 4070 reached the African Round result twice with Vulkan. Both result screens show 14th and 1:22.256. For refreshes 4900 through 9750, each pass recorded 4,851 intervals.

| Run | Refreshes/s | p95 ms | p99 ms | Maximum ms | Over 50 ms | Audio underruns |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Vulkan A | 55.09 | 21.06 | 22.63 | 31.21 | 0 | 0 |
| Vulkan B | 56.41 | 20.98 | 22.72 | 29.53 | 0 | 0 |

Both tests explicitly selected Vulkan with Auto enabled. A separate checkpoint run confirmed that the patched Windows default selects Vulkan and takes one 2x to 1x step. The adapter loop keeps DX12 available. The only logged hitches over 50 ms in the full Vulkan sessions were at frame 11401, immediately after saving the QA state.

Repeat the manual F1 probe described above at 3x with the native shaders prepared during initialization. The first 1x switch reused those shaders. The maximum over 718 intervals was 55.44 ms at frame 6551, down from 1479.63 ms. Audio had no underruns. Startup paid 923 ms for the extra set in this run. Other manual destinations can still trigger compilation. The original reporter's RTX 3070 and the fallback on a DX12-only system remain untested.
