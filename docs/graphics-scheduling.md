# Graphics scheduling

## Depth reads at 1× and 2×

The game reads current depth before the CPU can advance. In the sampled driving scene the renderer combines three FIFO reads into one transfer. A 4×4 rectangle may span several pages. At 2× the renderer still resolves samples before copying them back.

After a successful one-page read or a depth read up to 4×4, the renderer counts primitives across completed batches. At a batch boundary after at least 1,800 primitives, it may submit the work while the CPU prepares later objects. It keeps draw order and reads the depth result from the current frame. The hint expires after one use or two vertical blanks. Profiling, chip capture and the hardware raster path keep their existing batching.

The default applies to NVIDIA on Direct3D 12 and Windows Vulkan, and to integrated Intel GPUs on Windows Vulkan. The selected adapter determines the policy after backend fallback. At 3× and above the renderer keeps the previous schedule. To compare with early submission disabled in a PowerShell session, run the usual launch command after setting the following variable.

```powershell
$env:PS2_EARLY_FIFO = '0'
```

Remove the setting with `Remove-Item Env:PS2_EARLY_FIFO`. Setting it to `1` opts other adapters into the test at 1× and 2×. The scheduler can only reduce time spent waiting for graphics. A slow CPU frame can still miss the 60 Hz target.

### Windows Vulkan regression check

Replay the same 1,501 frames with four logical processors, first with the default and then with the override set to 0. Check the selected adapter, the adaptive scheduling message and the number of compiled VU0 programs (41 on the reference disc). Compare the frame log after the first 40 frames. Check audio underruns and stretch separately. Capture matching pictures in a separate pass because saving frames changes how the renderer schedules work.

On an RTX 4070 the rebuilt default reached 59.96 FPS against 54.67 FPS with the override in the paired diagnostic runs. The 95th percentile fell from 23.13 to 16.74 ms. Stretched audio fell from 9.28 to 0.02 seconds. Both runs ended at the same guest cycle and had zero audio underruns. The capture comparison matched all 32 sampled pictures. This measures a short race segment on one PC.

## VU0 CPU cost

The VU translator uses four 32-bit lanes for exact MUL and OPMULA instructions with at least three active lanes. On SSE2 it multiplies the even and odd mantissas in separate 64-bit products before truncating. This preserves zero, overflow and sign handling from the scalar reference. Other targets use the scalar calculation. Programs with unsupported control flow still run in the interpreter.

For a comparison, check the startup line reporting compiled VU0 programs first. A local build for the Japanese disc reported 41. This count can vary with recordings. Linking a test runner with the runtime's weak registration stub ahead of the game archive can silently select the interpreter. Exclude such runs. Use PS2_VU0_VERIFY=1 for a separate correctness run and leave it unset for normal timing.

## SDL presentation

The compatibility renderer waits for the host submit job to enqueue drawing before it copies the resulting pixels. At 3× and 4× it can overlap that job with the CPU reading a completed buffer. On NVIDIA Direct3D 12 at these scales, a full ring waits for its oldest submitted copy. Standard presentation does not use this readback path.

For repeatable tests, keep the same renderer, output size, input recording, cache and game revision. Check the slowest 60-frame window and audio stretching alongside FPS. An SDL display dispatch is evidence of submitted work and does not guarantee a unique visible picture. A positive `PS2_HITCH_LOG` disables the submit worker, so compare normal play separately from detailed stall traces.

At 3× and above, the asynchronous SDL path reads one row per duplicated pair from a single interlaced display circuit. It restores the full rows after deinterlacing. Progressive pictures, overlays, odd heights and the live renderer retain full readbacks. Set PS2_GPU_PAIRED_ROWS=0 to compare the original transfer path. Keep the display scale fixed for both runs.
