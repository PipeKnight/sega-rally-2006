# Arcade CPU scheduling on Windows

## Accelerating during setup

The SLPM-66212 version 1.00 primer now holds Cross from field 10650 through 12849 and stops at 13000. The v3 marker invalidates the previous stationary primer once. The additional input runs on an isolated card. Other disc revisions keep the existing fallback.

Run the opening primer with an empty cache. To check **VU1** independently, use the same local runner in both comparisons and skip the VU0 relink on the QA copy. Load the Arcade checkpoint before field 6502 with a separate copy of the newly prepared cache. Press Cross at 6510 for 340 fields. Check the actual number of programs loaded and runtime compilation messages. A library from another generator version can be ignored even when the file is present.

On Windows with Vulkan, SDL and Low Spec, the 11200-field primer loaded 33 programs and the 510-field start still triggered compilation. With the new primer both runs loaded 34 and no compilation was observed. On four efficiency cores mean speed changed from 23.33 to 25.78 Hz. With unrestricted affinity the corresponding figures were 47.28 and 39.80 Hz. Background load varied. These are individual observations, not evidence of a general throughput gain.

The extended check held Cross for 1400 fields during an 1800-field run. The same 34 programs covered the entire segment with no additional compilation. The run averaged 41.71 Hz and the slowest rolling 60-field interval reached 30.79 Hz. The device received 30.03 seconds of game sound in 42.86 seconds without an underrun. Time stretching was still needed. This is a cache coverage fix. Test sustained performance on a handheld separately.

## Vulkan submissions in Low Spec, 20 December

On Windows, Low Spec with SDL and the default Vulkan preference or an explicit Vulkan selection now submits GPU work on a worker when at least four logical CPUs are available. The process affinity mask takes precedence over the machine count. This leaves the tile builder on the existing path. PS2_GPU_SUBMIT_THREAD=0 opts out. Explicit Direct3D 12, standard presentation, Low Spec Single and headless tests keep their existing behavior. Linux already enables the submission worker in the pinned backend.

The comparison loaded the same SLPM-66212 Arcade checkpoint, held Cross for 340 fields and ran for 510 fields at 1× in a 640×480 SDL window. Each timed slice after the first 40 samples had 7,506,761 shapes. On an i7-12700 with RTX 4070 under varying background load, the following are individual measured rates in Hz.

| Logical CPUs | Original | Submission worker |
|---|---|---|
| 4, worker first | 24.53, 20.77 | 25.44, 24.95 |
| 4, original first | 27.61, 22.54 | 26.21, 27.27 |
| 8, original first | 21.41, 32.77 | 28.87, 31.64 |

These are short, alternating samples. Four-CPU mean throughput increased from 23.86 to 25.97 Hz. Individual runs overlap and the eight-CPU result has substantial variance. Zero dry events included extensive time stretching. A concurrent desktop workload, a restricted affinity mask and a discrete GPU do not reproduce the Ally X power envelope. Compare matched courses and fixed power profiles on the handheld before estimating its speed or comparing with PCSX2. The actual attached log came from an RTX 5080.

## Coarse hitch timing in Arcade, 20 December

A 15-car scene sends over 4,000 GIF messages per displayed picture. At the launcher's 250 ms diagnostic threshold, the window thread was asking Windows for its CPU clock before every packet. The timing patch keeps a wall timer for each message and the picture-wide CPU timer. For GIF packets with thresholds of 100 ms or higher, a slow message reports elapsed time and the frame number. It omits the individual CPU duration. Other message types and detailed thresholds below 100 ms retain per-message CPU timing.

To reproduce, use the same local Windows state at field 6500, Vulkan at 1x, SDL with its D3D11 driver, VSync off, inline VU1, 640×480 and no image capture. Hold Cross starting at 6510. Compare 4,159 intervals from 6542 through 10700. Keep the 250 ms threshold on both runners. Unset PS2_HITCH_LOG entirely for a control without timing. Setting it to 0 selects a 30 ms threshold on this backend.

| Run | Mean FPS | Lowest rate over 60 fields | p99 ms | Worst ms | Stretched audio (s) | Underruns |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original A | 54.77 | 40.66 | 25.53 | 28.90 | 40.43 | 0 |
| Coarse B | 54.95 | 40.87 | 25.32 | 28.16 | 35.65 | 0 |
| Coarse C | 55.22 | 40.92 | 25.08 | 28.27 | 35.05 | 0 |
| Original D | 57.51 | 41.52 | 24.80 | 28.41 | 12.63 | 0 |

All four runs drew the same total number of primitives. Short trials favored coarse timing by 1.54 and 0.21 FPS, but the reverse long comparison did not. The change removes repeated system calls. A consistent FPS gain remains unproven under variable host load. Changing graphics APIs, tile size, VU spin or worker settings did not establish a reliable 60 FPS solution. Keep those settings unchanged. The slowest rolling window and time-stretched audio are now recorded by scripts/race_metrics.py. Stretch is a whole-session duration and can be nonzero even with no underruns.

As a diagnostic regression test, inject one 335 ms sleep into a GIF message at field 6600 of the same replay in a disposable runner. The 250 ms threshold reported 335.7 ms and the field number. A 15 ms threshold reported 335.3 ms and 0.0 ms of thread CPU time. The release patch contains no injected delays. The patched files matched the benchmark sources after a clean application of the complete patch stack.

## Earlier scheduling changes

[Issue #3](https://github.com/PipeKnight/sega-rally-2006/issues/3) reports about 40 FPS in Arcade and almost 60 in Time Trial. The local comparison found additional work in Arcade but did not reproduce a sustained 40 FPS on this PC.

Both Windows launch paths now run vector work without a dedicated VU thread for interactive native 1x play when the process has access to one to four logical processors. This applies to all modes on that configuration. It does not change affinity, physics, the timing target or picture size. Low Spec already selects this behavior. The new heuristic leaves Auto Scale, higher fixed scales, headless runs and explicit PS2_NO_VU_THREAD settings alone.

## Reproduction on 2026-12-19

Use a local Japanese disc, a 15-car Arcade start and a solo Time Trial. Confirm the car count on screen before timing. Use the same state and input for each pair, separate disposable memory cards, a warm cache, Vulkan, a 640x480 window, 1x, adaptive FIFO scheduling and Mailbox presentation. The tested host had an i7-12700 and RTX 4070. Its runner reported 41 compiled VU0 programs. Affinity masks 0x01, 0x05 and 0x55 applied only to benchmark processes. Restore frame 6500 for Arcade or 11400 for Time Trial, hold Cross from the tenth frame and log 510 frames without image capture. Compare the default environment against PS2_NO_VU_THREAD=1. These measurements exercise the setting directly. Launcher tests verify its selection independently.

| Available logical CPUs | Arcade FPS, default | Arcade FPS, inline VU | CPU ms, default | CPU ms, inline VU |
| --- | --- | --- | --- | --- |
| 1 | 52.08 / 54.64 | 59.28 / 58.74 | 17.09 / 15.29 | 13.42 / 12.36 |
| 2 | 59.94 / 59.97 | 59.95 / 59.96 | 15.62 / 14.46 | 13.26 / 13.16 |
| 4 | 59.92 / 60.14 | 59.98 / 59.91 | 16.95 / 15.09 | 13.12 / 12.56 |

Each cell contains two runs. FPS uses elapsed time across 469 frame intervals after excluding the first 40. On one processor the 95th percentile dropped from 41.42 / 36.23 ms to 19.13 / 21.63 ms. Including all 509 intervals, the slowest rolling 60-frame window improved from 44.1 / 46.5 to 54.6 / 54.4 FPS. One baseline run logged an audio underrun. Neither inline run did. The frame log does not include every startup and shutdown wait.

The longer two-processor baseline averaged about 15,528 shapes per Arcade frame and 7,660 in Time Trial. Both ran near 60 FPS. Course sections differed, so this cannot isolate the cost of opponents. The two-processor change reduces CPU time while keeping throughput. Four processors already sustained the target, so that default stays unchanged.

## Vulkan recovery in v0.1.14

On Windows at native scale or Low Spec, the launcher checks the last eight runner logs for the most recent matching standard Vulkan session. A screen acquisition or submission and presentation delay of at least one second selects SDL presentation on the next launch. The game can keep rendering on Vulkan. SDL bypasses the WebGPU surface that stalled. The launcher checks the start and end of each log, so a stall buried in a long diagnostic trace may go undetected.

To bypass that surface before the first stall, select **Window presentation > SDL compatibility** or use `--presentation sdl`. To retry the original path explicitly, use `--presentation standard`. A clean standard Vulkan log takes priority over an older stall. Explicit Direct3D 12, higher scales, Auto Scale and headless runs skip the recovery check. This does not change saves, affinity or the graphics driver.

The two original Time Trial logs reported 15,748 ms and 6,961 ms inside the submit and present interval. The per-picture breakdown pointed to presentation. Both logs selected recovery. A controlled test delayed surface acquisition by 12 seconds on picture 348. Arcade and Time Trial both reproduced an audio underrun and a 12-second frame with the default surface. SDL kept the Vulkan renderer and avoided this test hook in both runs. Both measured 59.89 FPS with zero underruns. Without injection, the paired native-scale Arcade runs measured 59.95 FPS with each output. This shows the affected surface can be bypassed. It does not identify a driver fault or prevent the first stall.

## Four-processor comparison for v0.1.15

Use the same Arcade setup above with affinity 0x55. Extend Cross to 1,600 frames and run through frame 8000. Compare 1,459 intervals per run in ABBA order, first with a dedicated VU worker and then with inline VU work. For Direct3D 12, verify the log selects DXC with both compiler DLLs beside the runner. Repeat in BAAB order. Every measured run processed the same 20,724,280 shapes. Other QA jobs were active on this PC.

| Backend | VU worker | Runs | Mean CPU ms | Mean FPS | Longest frame ms | Audio underruns |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Vulkan | Dedicated | 2 | 15.83 | 59.99 | 25.12 | 0 |
| Vulkan | Inline | 2 | 14.00 | 59.95 | 29.85 | 0 |
| Direct3D 12 | Dedicated | 4 | 15.72 | 59.71 | 77.36 | 0 |
| Direct3D 12 | Inline | 4 | 14.19 | 59.71 | 80.86 | 1 |

The change reduces processor time at a similar frame rate. One inline Direct3D 12 run logged 0.42 seconds of silence. The repeated pair did not reproduce that interruption. Audio totals cover the whole process, including time outside the frame sample. The 40 FPS report remains open. To compare the old scheduling on the same machine, set PS2_NO_VU_THREAD=0 before launching. Remove the override to restore automatic selection.

## Remaining checks

Separate Time Trial probes saw isolated presentation stalls around 15.76 seconds with Mailbox and 6.98 seconds with Immediate. Other desktop operations also stalled. Compare the same course and field on Direct3D 12 and Vulkan with presentation timestamps and a full race recording before treating the player's slowdown as resolved. Keep these outliers separate from the CPU comparison. A short race start cannot establish sustained frame pacing.

## Local follow-up after v0.1.15

The audio change borrows the short stall response from Tokyo Xtreme Racer 3. When sound production has been healthy, a late push can spend more of the existing queue after at least 32 ms. The automatic time stretch limit rises from 5x to 8x during this recovery or an Auto Scale transition. This preserves the ordinary buffer size and the existing override. Stretched audio can sound different. A held game still drains the queue.

In a disposable build only, delay the start of pace() by 25 ms every 40 frames before frame 6780, then 125 ms at 6800 and 6950 and 335 ms at 7100 and 7500. Use the same Arcade state, Vulkan and four processors as above. Hold Cross from 6510 through the test. Each run covered 1,280 frames with 17,797,974 shapes across the 1,239 measured intervals.

| Audio policy | Underruns by run | Silence in seconds | Longest frame in ms |
| --- | --- | --- | --- |
| Previous | 2 / 2 | 0.17 / 0.15 | 352.32 / 348.44 |
| Short stall recovery | 0 / 0 | 0.00 / 0.00 | 354.30 / 348.82 |

This protects sound during short interruptions. It does not shorten a blocked frame. A separate 1.2 second Direct3D 12 interruption produced audible-length silence on the baseline. Do not expect this reserve to cover a wait that long.

Repeat with the unmodified timing loop on four processors. Use ABBA order over 1,800 frames at 1x without video capture, hitch tracing, audio push logging or presentation logging. Each sample has 1,759 intervals and 25,155,707 shapes. Neither build exhausted the sound queue. The limited sample and background activity prevent attributing changes in processor use to sound recovery alone.

| Audio policy | Mean FPS | Slowest 60-frame window in FPS | Longest frame in ms | Seconds of stretched playback |
| --- | --- | --- | --- | --- |
| Previous | 59.79 / 59.99 | 56.4 / 58.8 | 48.67 / 37.23 | 0.55 / 0.73 |
| Short stall recovery | 59.99 / 59.99 | 59.0 / 59.9 | 33.84 / 16.85 | 0.28 / 0.00 |

### Eight logical processors

Restore frame 6500 and hold Cross for 1,800 frames from 6510 with affinity 0x5555, Vulkan at 1x and the local audio change. Disable per-picture and audio push logs. Use the frame log with a 45 ms hitch threshold. Compare the two VU settings in ABBA order. Exclude overlapping runs. Each sample has 1,759 intervals and 25,155,707 shapes.

| VU mode | Mean FPS | 95th percentile in ms | Slowest 60-frame window in FPS | CPU ms per frame |
| --- | --- | --- | --- | --- |
| Inline | 58.44 / 59.98 | 21.25 / 16.72 | 47.3 / 59.4 | 15.28 / 14.50 |
| Dedicated | 59.97 / 59.91 | 16.72 / 16.73 | 59.8 / 58.1 | 14.41 / 15.32 |

No run exhausted the queue. An earlier 2,400-frame test showed lower CPU time with inline work but worse minimum windows. Keep the four-processor threshold. A separate experiment reducing the early wake interval from 0.8 to 0.35 ms showed no consistent CPU benefit and was dropped.

### Longer two-processor trial

Use affinity 0x05 and inline VU work with the same Arcade start and held Cross. Keep frame timing enabled and disable capture and detailed tracing. The first 7,200-frame run overlapped other tests at the start. The workload fell to about 193 shapes per frame near frame 10735, so stop the comparison at 10700. Repeat just the first 4,200 frames after the other suites finish. Both measured segments covered 4,159 intervals with 61,235,776 shapes.

| Other tests | Mean FPS | Slowest 60-frame window in FPS | 99th percentile in ms | Longest frame in ms |
| --- | --- | --- | --- | --- |
| Active at start | 59.25 | 47.45 | 22.96 | 41.01 |
| Finished | 59.97 | 58.10 | 16.95 | 48.96 |

Both entire sessions reported zero underruns and zero dropped samples. The isolated 70-second session used time stretching for 0.17 seconds, including 0.02 seconds at the emergency limit. These counters do not establish perceptual quality. The test constrains a desktop processor and does not reproduce the player's hardware or cover a race to the finish.

## v0.1.16 and issue #4

The [latest player report](https://github.com/PipeKnight/sega-rally-2006/issues/4) puts Arcade at 45–55 FPS with Time Trial nearly perfect. The following Windows test uses the same Arcade start as above with affinity 0x30000 and a 640×480 window. It measures two efficiency cores on a desktop CPU, not the player's system.

One direct Vulkan run spent 18,278.5 ms inside present, with only 0.1 ms in acquisition and 0.9 ms in submission. Another test with experimental graphics scheduling spent 4,779.1 ms in present. The first run logged 18.09 seconds of silence. Waiting until the next launch to avoid this path still exposes the player to the first freeze.

On Windows, Automatic now sends both Low Spec variants through SDL on Vulkan immediately. Rendering stays on the GPU. Standard explicitly opts out and SDL compatibility forces that output. The previous log-based recovery remains for regular 1x. The normal renderer and the game clock have not changed.

For the repeated test, use 740 frames, skip the first 40 and compare 699 intervals with the same input. The SDL runs measured 49.30 and 47.50 FPS with longest frames of 45.02 and 49.47 ms. An experiment that submitted smaller batches earlier measured 45.04 and 45.95 FPS between those runs. It was dropped. Other loaded SDL runs were slower. One reported 8.17 seconds of silence over 27.30 seconds of device time while the entire frame trace covered only 19.03 seconds and peaked at 190.08 ms. The gap cannot be assigned to any recorded frame. Capture device start and teardown timestamps before treating it as an in-race stall.

SDL bypasses the observed Vulkan surface wait. CPU time and synchronous downloads still limit Arcade. Do not treat this change as a sustained 60 FPS fix.

## Windows native-scale SDL follow-up, 19 December

The prepared and first-run launchers now run VU1 on the game thread at fixed 1x with SDL presentation. The window thread stays separate. Higher resolution, Auto Scale, explicit overrides and standard presentation on larger CPUs keep their previous policy.

Four 4,200-frame trials on the same Arcade input used a Core i7-12700 with all logical processors available, RTX 4070, Vulkan, SDL output, 640×480, VSync off and no capture. Each measured 61,235,776 shapes over 4,159 intervals after warmup. The audio totals include startup. Stretch seconds count the duration of affected audio, not the length of a pause.

| VU1 | Mean FPS | Lowest rolling 60-frame FPS | p99 ms | Worst ms | Stretch seconds | Audio underruns |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Worker | 58.91 | 52.48 | 21.98 | 47.16 | 16.11 | 0 |
| Inline | 59.90 | 56.18 | 18.31 | 31.03 | 0.83 | 0 |
| Inline repeat | 58.32 | 49.60 | 21.20 | 24.43 | 16.28 | 0 |
| Worker repeat | 58.03 | 48.11 | 21.98 | 25.20 | 20.54 | 0 |

Reversing the order preserved a smaller advantage for inline execution. The repeats needed 71.91 and 72.24 seconds for 70 seconds of guest sound. No samples dropped. In the slowest inline repeat window starting at frame 8238, audio pacing waited 0 ms and the window handoff averaged 0.01 ms. Inspect the work before handoff there, including graphics readback and host scheduling. More queued sound alone cannot remove the frame deficit.

The inline run delivered 70 seconds of guest sound over 69.99 seconds of device time. Shorter alternating 899-interval samples overlapped (59.93, 59.95, 59.45 and 59.92 FPS in worker, inline, inline and worker order). The Intel UHD 770 Direct3D 12 test averaged 40.86 FPS. These trials do not establish locked 60 FPS. Background GPU activity varied. Compare rolling frame windows and sound on the same grid before extending this policy to other backends.

For the audio test, inject 1,050 ms in pace at frame 6640 and 1,500 ms between the end of emulation and the window thread join. Before the fix both events registered as underruns. After the fix the real interruption at 6640 still registered. The device faded the last partial buffer and accounted for 1.323 seconds of shutdown separately. The test delay is absent from the patch. This explains a possible source of post-race silence, without establishing the cause of the earlier eight-second observation.

## Verify the submission worker in the running game

On Windows the SDL launcher requested both a worker and PS2_HITCH_LOG=250.
The GPU backend serializes submissions during full hitch tracing, even when
PS2_GPU_SUBMIT_THREAD=1 is present. Setup 27 adds a separate timer for SDL
upload, draw, present and readback. With a worker selected, the launcher sets
PS2_SDL_TIMING=1 instead of adding full tracing. SDL stalls of at least 250 ms
still produce the messages used for driver recovery. Explicit PS2_HITCH_LOG
takes priority and can still disable the worker by design.

To reproduce, use the warmed SLPM-66212 Arcade checkpoint above, Low Spec,
Vulkan, SDL, inline VU1, 640×480 and PS2_GPU_WGPU_TIME=60. Alternate the old
and new logging options on identical input. Check for **on the submit thread**
and a positive jobs count in the timing lines. Merely checking the environment
is insufficient. Confirm the SDL driver line as well.

| Fields | CPU affinity | Full tracing, Hz | SDL timing only, Hz |
|---|---|---|---|
| 630 | Four efficiency cores | 14.77, 23.40 | 25.30, 19.75 |
| 630 | Unrestricted | 35.21 | 37.02 |
| 800 | Unrestricted | 35.20 | 40.31 |

The full trace runs reported no worker jobs. SDL-only timing recorded about
two per field. The first restricted baseline suffered long scheduling pauses
and eight underruns. Do not use it to predict speedup. The unrestricted 800-field
pair had no dry events. Its slowest rolling 60-field interval improved from
29.65 to 35.66 Hz. The device was an RTX 4070 under variable desktop load.
Sustained full speed on a handheld remains unverified.

## Windows Low Spec display driver

The legacy SDL driver once blocked in Present for 7,095.9 ms with a
visible window. Automatic Low Spec on at least four available CPUs now
prefers the D3D11 SDL driver on first use. Vulkan still renders the scene.
The existing driver history retains a clean legacy session and backs off
after a visible D3D11 stall of at least one second. Explicit SDL driver
or presentation settings still win. The single-thread profile is unchanged.

Repeat the warmed Arcade start with four performance cores, inline VU1,
the submit worker, SDL timing only, 640×480 and accelerator held. Alternate
SDL_RENDER_DRIVER between direct3d11 and direct3d in the order below.

| 1,520 fields | Average FPS | Lowest rolling 60-field rate | p99 ms |
|---|---:|---:|---:|
| D3D11 | 43.64 | 36.38 | 28.67 |
| D3D9 | 43.03 | 29.44 | 35.03 |
| D3D9 | 42.54 | 30.58 | 34.44 |
| D3D11 | 43.88 | 37.02 | 28.58 |

No run exhausted the audio queue. Sound still stretched during slow play.
One D3D11 frame took 90 ms. This sample supports improved pacing on this
PC, without ruling out longer stalls or measuring an Ally X directly.

## Overlapping the Arcade depth read

Arcade drains a 4×4 Z24 rectangle in three reads per field. The CPU
waits once for the current page. Starting GPU work only after a slow
wait let a short wait turn the optimization off. A threshold of 1,600
primitives in one batch also missed scenes split across smaller batches.

On the existing 1× early FIFO path, a successful 8 KiB read now arms
the next large submission. Count 1,800 primitives across completed
batches, then submit at the next state boundary. Keep FIFO order and
the exact read fence. The window expires if the reads stop. The existing
hardware checks and PS2_EARLY_FIFO=0 override still apply.

Replay the 15-car Arcade opening from field 6502 for 1,520 fields,
four P-cores, Vulkan, inline VU, Low Spec with SDL D3D11 and a warm
cache. Exclude 40 fields and measure captures separately.

| Scheduling | Mean FPS | Lowest rolling 60 fields | p99 ms |
|---|---:|---:|---:|
| Single batch, run 1 | 44.72 | 31.32 | 33.57 |
| Single batch, run 2 | 44.96 | 30.84 | 33.42 |
| Accumulated, run 1 | 48.63 | 41.30 | 26.06 |
| Accumulated, run 2 | 49.03 | 43.18 | 25.71 |

Both controls and candidates arm on a successful page read. The first
two rows are an intermediate build. Compare with the released baseline
above separately. Background work varied. Frames 6577, 6650 and 6762
matched byte for byte between the two schedules. Neither final run
starved audio, although 25.37 seconds of sound still took 30.8–31.04
seconds to play. Sustained 60 FPS remains open.

## Local VU0 returns and native-scale transfers

The earlier runner-only relink could pick the runtime's empty weak VU
table before searching the game library. Repeat comparisons with the
generated table linked explicitly and check the startup counts. This
affects the test harness. The regular setup already relinks its game.

The 15-car Arcade recording contains 44 VU0 programs. Three use BAL
with a local return and a square root. Their entire code is in the
original recording. Plan stalls with the known return sites, keep Q
timing on the same instruction graph as the interpreter and preserve
the full-state fallback on unexpected jumps. Indirect JALR programs
keep their existing restrictions.

Use PS2_VU0_VERIFY=1 for correctness only. Over the first 440 fields,
the comparison passed 6.17 million calls without a register or memory
mismatch. The previous generator interpreted about 462,000 calls.
At 1× the queued readback can use the encoder of the preceding draws.
The map request still waits for queue submission. PS2_FAST_FIFO=0
restores the separate copy. All 441 mapped pages matched byte for byte
in the separate, combined and combined-with-submit-thread runs.
Capture screenshots separately because dumping frames changes threading.

With combined copies in both builds, the 800-field comparison from
6502 used Vulkan, SDL D3D11, inline VU, a warm cache and the submit
thread. Exclude the first 40 fields. Run the new version first and
last. The machine was busy, so compare the paired runs only.

| Compiled VU0 programs | Mean FPS | Lowest rolling 60 fields |
|---|---:|---:|
| 44 | 43.78 | 41.32 |
| 41 | 37.29 | 32.34 |
| 41 | 36.96 | 32.65 |
| 44 | 43.95 | 41.34 |

These are local measurements on an i7-12700 and RTX 4070. A steady
60 FPS on handhelds and desktops remains an open target.

## Repeating the Arcade timing check

### VIF unpacking

In the African Round checkpoint at field 12600 the next 630 fields
include 99,649 masked V4-8 fill commands with CL 0, WL 1 and mask
0x55. These write 2,258,835 vectors from the row register without
consuming payload. The optimized loop repeats ROW directly. It still
wraps at the end of each vector unit's memory. The second fast path
copies contiguous V4-32 blocks only when the ranges are disjoint.
Without SSE4.1 there is also a linear S-8 expansion. Wrapped data,
skips, mixed masks and modified data retain the original dispatcher.

On an x64 development machine run
`python scripts/check_vif_unpack.py PATH_TO_PATCHED_BACKEND --compiler clang++`.
The check compiles the unpacker twice and compares destination memory,
row registers and NUM against the original implementation. It also
measures individual commands. A faster fill is a small fraction of a
frame. Use a separate uncaptured run for gameplay measurements.

### Presentation and readback

Use the prepared runner from field 6502 with the same card and cache
copy for each run. Hold Cross at 6510 for 1400 fields. Use 1× at
640×480 with PS2_GPU_BACKEND=vulkan, PS2_GPU_SUBMIT_THREAD=1,
PS2_NO_VU_THREAD=1 and PS2_ROAD_AF=0. Leave PS2_SDL_RENDERER unset
for direct presentation. Set PS2_FRAME_LOG to a separate file for each
test and disable screen capture and verification. These are runner
settings. Low Spec normally selects SDL presentation on Windows.

The instrumented native-scale comparison measured 0.876 ms before
the map request and 1.948 ms finishing a readback. The combined
submission measured 0.586 and 1.504 ms respectively. With a submit
thread the corresponding figures were 0.435 and 1.038 ms. These
include host scheduling and queue delays. All 441 requests matched
the original offsets and data, including two distinct page contents.

Direct Vulkan averaged 59.98 and 59.97 FPS over two short starts.
The D3D11 presentation path occasionally spent more than 50 ms
uploading one texture. Neither locking nor alternating textures
eliminated the stall. Keep the existing presentation override and
recovery policy.

Measure fields 6542 through 9100 to exclude startup and the low-draw
tail. In a long repeat the first segment averaged 59.98 FPS at 40%
total CPU load, then 48.21 FPS at 97% load. A separate 2700-field
run with inline VU1 at 42% total load averaged 60.00 FPS with a
minimum sliding rate of 58.84 FPS and a 21.49 ms maximum interval.
The device queue stayed fed and 44.95 seconds of game sound took
44.95 seconds to play. Another run at 43% load averaged 59.97 FPS
with a minimum of 59.37 FPS, a 22.93 ms maximum and no net audio
stretch. A VU1 worker gave 59.59 FPS with a minimum
of 53.44 FPS at 57% total load. Varying system load prevents a
causal comparison. Repeat on the same input before changing defaults.

## VU0 arithmetic and full Arcade races

The generator handles ADD, SUB, MADD, MSUB and OPMSUB with three or
four active components together. It uses integer exponent fields and
one alignment guard bit. It keeps the existing multiply step separate
from addition. Programs with fewer active components retain the scalar
path. Run `python scripts/check_vu0_add.py BACKEND --compiler clang++`
against the patched source tree. The check compares all exponent pairs,
signed zero, cancellation and random inputs across four rounding modes.
It also compiles the emitted OPMSUB expression to test the lane order.

Use the Japanese 1.00 African Round grid, 15 cars, a warm cache, Vulkan,
1× and automatic pacing. Restore field 9930, press Cross at 9933 for
8060 fields and run to 15300. Time fields 10046–14718 inclusive without
capture. Compare each 60-refresh window, advancing by one refresh.
On the i7-12700 and RTX 4070 the following runs used 44 compiled VU0
programs. The internal resolution was 512×480 throughout.

| Output window | Mean FPS | Lowest 60-refresh FPS | 99th percentile ms | Longest frame ms |
|---|---:|---:|---:|---:|
| 640×480 | 59.99 | 59.86 | 16.73 | 17.69 |
| 640×480 | 60.00 | 59.97 | 16.72 | 17.38 |
| 1280×720 | 59.99 | 59.89 | 16.76 | 17.85 |

No measured run exhausted the audio queue, dropped samples or needed
time stretching. Host load varied. The figures describe this machine
and replay only. For a throughput comparison use a separate uncapped
run of fields 12660–13199. In control, candidate, candidate, control
order the rates were 95.18, 105.89, 107.42 and 94.06 FPS respectively.
Restore normal pacing for audio checks and gameplay.

## Windows Vulkan checks at two internal resolutions

Use the African Round replay above with a 640×480 window. Keep the
original limiter on and Auto Scale off. Compare the 4,673 driving
intervals without capture. Sample each sliding window of 60 intervals.
The earlier build had the same VU0 code and only scheduled early at
1× on NVIDIA. The current build also schedules at 2× and recognizes
integrated Intel adapters on Windows Vulkan.

| Adapter and internal resolution | Build | Mean FPS | Lowest 60-refresh FPS | p99 ms | Frames over 20 ms |
|---|---|---:|---:|---:|---:|
| UHD 770, 512×480 | Earlier | 44.87 | 35.29 | 30.11 | 3,552 |
| UHD 770, 512×480 | Current | 54.53 | 44.63 | 25.17 | 1,093 |
| RTX 4070, 1024×960 | Earlier | 55.04 | 40.27 | 24.87 | 768 |
| RTX 4070, 1024×960 | Current | 59.84 | 53.00 | 18.23 | 22 |
| RTX 4070, 1024×960 | Repeat | 59.94 | 56.90 | 17.75 | 14 |

All five runs reached field 15300 at guest cycle 75,202,629,350.
Each reported 5,370 new pictures, zero audio underruns and zero
dropped samples. Time stretching remained active for 63.15 seconds
on Intel and 1.39–1.49 seconds on NVIDIA in the current runs.
Background load varied. The longest frame in one RTX run was 53.1 ms.
These results do not establish locked 60 FPS.

In separate capture runs, 16 Intel and 13 NVIDIA pictures matched the
earlier build byte for byte. With process affinity limited to four
efficiency cores of the i7-12700, UHD 770 averaged 40.62 FPS at 1×.
The slowest window fell to 26.00 FPS. A 540-interval corner sample at
2× on the same cores averaged 10.43 FPS with audio starvation. Start
at 1× on integrated graphics. Affinity does not simulate a different
memory system or power budget.

## Send the filtered window image after a depth read

At 1× on integrated Intel Vulkan, a completed small depth probe can
predict another one at the next refresh. The GS still draws the scene
and copies the display into the field buffer in the original order. The
worker can submit the final window filter after the depth copy, while
the CPU uses its result. This leaves sharpening and edge AA enabled.
The next acquire, resize, overlay update or shutdown drains a pending
window pass even if the predicted read never arrives. This requires
the submit worker. Set PS2_DEFER_PRESENT=0 for the previous ordering.

Test on Windows with the same 15-car African Round replay as above.
Use the normal limiter for the race and disable captures. Keep the
window at 640×480 with fixed 512×480 internal resolution. The timed
interval is 4,673 refreshes, including the last corner. Check audio
and guest totals across all 5,370 refreshes of the replay.

| Order | Host CPU | Mean FPS | Lowest 60-refresh FPS | p99 ms | Over 20 ms | Stretched audio s |
|---|---:|---:|---:|---:|---:|---:|
| Deferred | 58.2% | 58.76 | 43.66 | 24.75 | 254 | 22.21 |
| Previous | 68.8% | 52.95 | 42.75 | 25.88 | 1,452 | 76.97 |
| Deferred | 66.5% | 56.80 | 46.42 | 26.05 | 589 | 35.31 |
| Deferred, host near saturation late in race | 56.4% | 52.97 | 33.20 | 35.63 | 1,305 | 44.57 |

Each run ended at cycle 75,202,629,350, with 5,370 new pictures,
83,958,615 primitives in the interval log, no interpreted instructions,
no audio underruns and no dropped samples. In the last run, CPU usage
exceeded 97% near the end and one interval reached 111.71 ms. Do not
infer a fixed speedup from full runs under different host loads.

To isolate scheduling, run the corner checkpoint uncapped with
PS2_WAIT_STATS=1 and PS2_GPU_WGPU_TIME=60. In the initial prototype
at 35–38% host CPU usage, control, candidate, candidate and control
averaged 63.77, 72.90, 72.78 and 63.63 FPS. The median reported wait
for downloads fell from 7.54–7.58 ms to 5.52–5.62 ms. The final patch
also requires an actual depth probe and keeps overlays on the original
path. Separate runs of that patch with scheduling on and off produced
13 byte-identical pairs of game images. These are pre-filter captures.
Run scripts/Test-DepthProbe.py on the patched backend to exercise the
prediction, handoff and fallback drain without a GPU.

## Packing VU0 flags on exit

When a compiled VU0 program has no MAC or status readers, no FSSET and
no dynamic call fallback, the most recent result determines the final
MAC and low status bits. The generator keeps that vector and tracks
sticky zero, sign and overflow across all written lanes. An exact VU0
result can reach the maximum magnitude even when the last instruction
does not. Stop, budget and interpreter exits also commit the flags.
Use the generator's eager flag mode for comparison.

Run `scripts/check_vu0_add.py` against a patched tree to compare the
two calculations across 16 masks and 4,096 initial status words. In a
separate African Round verification run, 76,197,376 compiled calls matched
the interpreter's registers and memory. Another 6,443 calls used only the
interpreter. All 13 pre-filter reference images matched.

On the i7-12700, alternating old and new implementations on identical
inputs in 16-call batches gave weighted medians of 144.33 and 132.01 ns
per eligible call across 8,473 sampled pairs. Some short programs got
slower. A separate timed run on UHD 770 with Vulkan at fixed 1x averaged
59.21 FPS over 4,673 driving intervals, with 52.50 FPS in the slowest
60-frame window. Audio stretching was still active. These timings do
not demonstrate a sustained 60 FPS.

## First reads of a moving depth probe

A small depth sample can cross a new page as the camera moves. With
the GS queue active, the first visit now uses the same asynchronous
copy as a repeated visit for depth rectangles up to 4 by 4. The CPU
still needs the full span before consuming it. If the queued read
fails, exact_download copies that span synchronously. Color reads
and larger transfers retain the previous range history policy.
Run scripts/Test-DepthProbe.py on the patched backend to exercise both
paths, page crossings and the fallback.

On the African Round replay above, the two 30-frame sections starting
at 13850 and 13940 had no frames over 20 ms across six timed runs with
this change. Separate captures matched the control for all 28 sampled
frames before filtering. The following runs used Vulkan on UHD 770 at
fixed 1x with a warm cache. The CPU column includes all host activity.

| Run | Host CPU | Mean FPS | Worst consecutive 60 FPS | Max ms | Frames over 20 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control | 26.0% | 60.00 | 59.34 | 22.69 | 7 |
| First reads queued | 25.7% | 60.00 | 59.94 | 17.21 | 0 |
| Repeat | 21.8% | 60.01 | 59.94 | 18.00 | 0 |
| Repeat with more host activity | 39.8% | 59.63 | 53.02 | 40.24 | 65 |

A separate run at 21.9% host CPU reached 77.01 ms at 13833, outside
both target sections. The two smooth runs do not establish a minimum
frame rate under all conditions. Audio stretching remained active,
with no queue underruns or dropped samples in the timed runs.

## Reading depth before independent sprites

The African Round replay has two full-screen sprites and a scratch
snapshot between the display pass and the small depth download. The
sprites have depth writes enabled in ZBUF. Their alpha test always fails
and the failure action permits only color writes. The shader therefore
leaves depth untouched.

The 1x Intel Vulkan renderer can now read the requested pages while
leaving those sprites queued. It checks every pending command, requires
one sprite per raster batch and excludes color pages that might overlap
the read. The existing fence still covers previously submitted work.
Unknown operations, possible aliases and address wrap use the original
order. This path requires deferred presentation. Setting
`PS2_FAST_FIFO=0` disables it along with combined copies.

Run `python scripts/Test-IndependentDepth.py BACKEND` after applying the
patches. The test compiles the eligibility checks with synthetic inputs
covering alpha failure modes, page aliasing and unsupported commands.

In a separate validation build, reading again after submitting the
sprites gave identical data for all 4,523 eligible transfers during the
race. The other 150 race intervals kept the existing path. Six captures
at fields 14015, 14033, 14053, 14065, 14083 and 14100 matched the control
byte for byte. The tile lists also matched over the entire replay.

The following Windows runs used the UHD 770 at 1x with three background
workers and unrestricted CPU affinity for the game. They used no capture,
extra read or GPU profiler. Host load varied between runs.

| Version | Host CPU | Mean FPS | Worst consecutive 60 FPS | p99 ms | Frames over 20 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control | 76.6% | 52.06 | 42.21 | 26.18 | 1575 |
| Early depth read | 74.6% | 54.29 | 45.63 | 24.81 | 1059 |

Neither run lost audio samples or exhausted the audio queue. Both still
needed tempo correction and fell below 60 FPS under heavy load.

Two diagnostic replays alternated the original and new paths in 45-field
periods, reversing the sequence for the second replay. After excluding two
intervals per transition, 4,300 intervals per mode remained. Median time
waiting for a mapped depth copy fell from 1.094 to 0.345 ms. Mean waiting
time fell in 47 of the 50 blocks of 180 fields. The 99th percentile wait
rose from 8.640 to 8.852 ms. The change helps typical reads but does not
eliminate long waits.
