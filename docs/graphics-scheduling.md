# Graphics scheduling

## Native resolution

At 1× the game reads current depth before the CPU can advance. In the sampled driving scene the renderer combines three FIFO reads into one 8 KiB transfer. Most of the wait precedes the small memory copy.

The adaptive scheduler watches for a successful page read blocked for at least 5 ms. On the next render-target change after 1,600 or more primitives, the renderer may submit that completed batch while the CPU prepares later objects. It keeps draw order, original batch boundaries and the depth result from the current frame. The scheduler spends its hint once, expires it after two vertical blanks and stops renewing it after four quick reads. Profiling, chip capture and the hardware raster path keep their existing batching.

The default applies to NVIDIA on Direct3D 12 at 1×. To compare the original schedule in a PowerShell session, run the usual launch command after setting the following variable.

```powershell
$env:PS2_EARLY_FIFO = '0'
```

Remove the setting with `Remove-Item Env:PS2_EARLY_FIFO`. Setting it to `1` opts other adapters into the test at 1×. The scheduler can only reduce time spent waiting for graphics. A slow CPU frame can still miss the 60 Hz target.

## SDL presentation

The compatibility renderer waits for the host submit job to enqueue drawing before it copies the resulting pixels. At 3× and 4× it can overlap that job with the CPU reading a completed buffer. On NVIDIA Direct3D 12 at these scales, a full ring waits for its oldest submitted copy. Standard presentation does not use this readback path.

For repeatable tests, keep the same renderer, output size, input recording, cache and game revision. Check the slowest 60-frame window and audio stretching alongside FPS. An SDL display dispatch is evidence of submitted work and does not guarantee a unique visible picture. A positive `PS2_HITCH_LOG` disables the submit worker, so compare normal play separately from detailed stall traces.
