# Arcade CPU scheduling on Windows

[Issue #3](https://github.com/PipeKnight/sega-rally-2006/issues/3) reports about 40 FPS in Arcade and almost 60 in Time Trial. The local comparison found additional work in Arcade but did not reproduce a sustained 40 FPS on this PC.

Both Windows launch paths now run vector work without a dedicated VU thread for interactive native 1x play when the process has access to only one or two logical processors. This applies to all modes on that configuration. It does not change affinity, physics, the timing target or picture size. Low Spec already selects this behavior. The new heuristic leaves Auto Scale, higher fixed scales, headless runs and explicit PS2_NO_VU_THREAD settings alone.

## Reproduction on 2026-12-19

Use a local Japanese disc, a 15-car Arcade start and a solo Time Trial. Confirm the car count on screen before timing. Use the same state and input for each pair, separate disposable memory cards, a warm cache, Vulkan, a 640x480 window, 1x, adaptive FIFO scheduling and Mailbox presentation. The tested host had an i7-12700 and RTX 4070. Its runner reported 41 compiled VU0 programs. Affinity masks 0x01, 0x05 and 0x55 applied only to benchmark processes. Restore frame 6500 for Arcade or 11400 for Time Trial, hold Cross from the tenth frame and log 510 frames without image capture. Compare the default environment against PS2_NO_VU_THREAD=1. These measurements exercise the setting directly. Launcher tests verify its selection independently.

| Available logical CPUs | Arcade FPS, default | Arcade FPS, inline VU | CPU ms, default | CPU ms, inline VU |
| --- | --- | --- | --- | --- |
| 1 | 52.08 / 54.64 | 59.28 / 58.74 | 17.09 / 15.29 | 13.42 / 12.36 |
| 2 | 59.94 / 59.97 | 59.95 / 59.96 | 15.62 / 14.46 | 13.26 / 13.16 |
| 4 | 59.92 / 60.14 | 59.98 / 59.91 | 16.95 / 15.09 | 13.12 / 12.56 |

Each cell contains two runs. FPS uses elapsed time across 469 frame intervals after excluding the first 40. On one processor the 95th percentile dropped from 41.42 / 36.23 ms to 19.13 / 21.63 ms. Including all 509 intervals, the slowest rolling 60-frame window improved from 44.1 / 46.5 to 54.6 / 54.4 FPS. One baseline run logged an audio underrun. Neither inline run did. The frame log does not include every startup and shutdown wait.

The longer two-processor baseline averaged about 15,528 shapes per Arcade frame and 7,660 in Time Trial. Both ran near 60 FPS. Course sections differed, so this cannot isolate the cost of opponents. The two-processor change reduces CPU time while keeping throughput. Four processors already sustained the target, so that default stays unchanged.

## Remaining checks

Separate Time Trial probes saw isolated presentation stalls around 15.76 seconds with Mailbox and 6.98 seconds with Immediate. Other desktop operations also stalled. Compare the same course and field on Direct3D 12 and Vulkan with presentation timestamps and a full race recording before treating the player's slowdown as resolved. Keep these outliers separate from the CPU comparison. A short race start cannot establish sustained frame pacing.
