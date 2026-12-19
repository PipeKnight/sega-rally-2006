# Arcade CPU scheduling on Windows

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
