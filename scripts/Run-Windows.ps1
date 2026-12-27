[CmdletBinding()]
param(
    [string]$LauncherAssembly,
    [Parameter(Mandatory)][string]$Disc,
    [ValidateSet('Inspect', 'Prepare', 'Play')][string]$Mode = 'Play',
    [string]$DataDirectory,
    [string]$SetupDirectory,
    [string]$BackendArchive,
    [ValidateRange(1, 16)][int]$Jobs = 8,
    [ValidateRange(0, 100000)][int]$FrameLimit = 0,
    [ValidateSet('Auto','On','Off')][string]$VSync = 'Auto',
    [ValidateSet('Standard','SDL')][string]$Presentation,
    [ValidateSet('1', '2', '3', '4', '6', '8', 'auto', 'low-spec', 'low-spec-single')][string]$RenderScale,
    [ValidateSet('off','2','4')][string]$RoadFilter,
    [ValidateSet('guest','base','blend')][string]$MipFilter,
    [ValidateSet('classic', 'racing-triggers', 'wheel')][string]$ControllerLayout,
    [ValidatePattern('^[0-9]{3,4}x[0-9]{3,4}$')][string]$WindowSize,
    [int[]]$CaptureFrame,
    [string[]]$Press,
    [switch]$Direct,
    [switch]$Fullscreen,
    [switch]$Widescreen,
    [switch]$WideCamera,
    [switch]$Headless,
    [switch]$NoSave
)

$ErrorActionPreference = 'Stop'
if ($RenderScale -in @('low-spec', 'low-spec-single') -or ([Environment]::ProcessorCount -le 2 -and !$PSBoundParameters.ContainsKey('Jobs'))) {
    $Jobs = [Math]::Min(2, $Jobs)
}
$root = Split-Path -Parent $PSScriptRoot
$local = Join-Path $root 'local'
$setup = if ($SetupDirectory) { [IO.Path]::GetFullPath($SetupDirectory) } else { Join-Path $local 'setup' }
$backendRevision = '157e1781de61c1b338986a8f6350024838c048f1'
$runnerRevision = 'setup-36'
$backend = Join-Path $setup "ps2-native-recomp-$backendRevision"
$toolchain = Join-Path $setup 'portable'
$archive = if ($BackendArchive) { (Resolve-Path -LiteralPath $BackendArchive).Path } else {
    Join-Path $setup "ps2-native-recomp-$backendRevision.zip"
}
$archiveHash = '4548F2B3354BB7CD10A42E93B1769AC4D21F69A1F22037F41A8B12A3C146DC4E'
$discPath = (Resolve-Path -LiteralPath $Disc).Path
if (![IO.File]::Exists($discPath) -or [IO.Path]::GetExtension($discPath) -ine '.iso') {
    throw 'Choose an extracted PS2 DVD ISO.'
}

$priorEnvironment = @{}
foreach ($entry in [Environment]::GetEnvironmentVariables('Process').GetEnumerator()) {
    $priorEnvironment[$entry.Key] = $entry.Value
}

[void][IO.Directory]::CreateDirectory($setup)
$lock = [IO.File]::Open((Join-Path $setup '.setup.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
$discHandle = $null
try {
    $discHandle = [IO.File]::OpenRead($discPath)
    if ($Mode -eq 'Prepare') { Write-Output 'progress 0.05 Preparing the local tools' }
    $env:TEMP = [IO.Directory]::CreateDirectory((Join-Path $setup 'temp')).FullName
    $env:TMP = $env:TEMP
    # Never publish a partial extraction. Older installers extracted directly into the cache.
    function Test-BackendFiles([string]$Folder) {
        foreach ($file in 'scripts/port.sh','scripts/portable.ps1','CMakeLists.txt','host/window.cpp','runtime/src/system.cpp') {
            if (![IO.File]::Exists((Join-Path $Folder $file))) { return $false }
        }
        return $true
    }
    function Install-VerifiedBackend([string]$Zip, [string]$Target) {
        $parent = [IO.Path]::GetDirectoryName($Target)
        $stage = Join-Path $parent ([IO.Path]::GetRandomFileName())
        [void][IO.Directory]::CreateDirectory($stage)
        try {
            $tar = Join-Path $env:SystemRoot 'System32\tar.exe'
            $name = [IO.Path]::GetFileName($Target)
            $candidate = Join-Path $stage $name
            $complete = $false
            if ([IO.File]::Exists($tar)) {
                try {
                    & $tar -xmf $Zip -C $stage
                    $complete = $LASTEXITCODE -eq 0 -and (Test-BackendFiles $candidate)
                } catch {
                    Write-Warning $_.Exception.Message
                }
            }
            if (!$complete) {
                Write-Warning 'Retrying the verified backend ZIP with .NET.'
                Add-Type -AssemblyName System.IO.Compression.FileSystem
                $retry = Join-Path $stage 'zip'
                [IO.Compression.ZipFile]::ExtractToDirectory($Zip, $retry)
                $candidate = Join-Path $retry $name
                if (!(Test-BackendFiles $candidate)) { throw 'The extracted backend is incomplete.' }
            }
            if ([IO.Directory]::Exists($Target)) {
                $saved = Join-Path $parent ('incomplete-' + [IO.Path]::GetRandomFileName())
                [IO.Directory]::Move($Target, $saved)
                Write-Warning "Preserved the incomplete backend in $saved"
            }
            [IO.Directory]::Move($candidate, $Target)
        } finally {
            # Only this invocation's private staging directory is disposable.
            if ([IO.Directory]::Exists($stage) -and [IO.Path]::GetDirectoryName($stage) -eq $parent) {
                [IO.Directory]::Delete($stage, $true)
            }
        }
    }
    if (!(Test-BackendFiles $backend)) {
        if ($Direct) { throw 'Run Prepare before launching this disc.' }
        if (!(Test-Path -LiteralPath $archive -PathType Leaf)) {
            $ProgressPreference = 'SilentlyContinue'
            Invoke-WebRequest -Uri "https://codeload.github.com/exoteric33/ps2-native-recomp/zip/$backendRevision" -OutFile "$archive.partial" -TimeoutSec 120
            if ((Get-FileHash -LiteralPath "$archive.partial").Hash -ne $archiveHash) {
                throw 'The downloaded backend archive does not match the pinned snapshot.'
            }
            Move-Item -LiteralPath "$archive.partial" -Destination $archive
        }
        if ((Get-FileHash -LiteralPath $archive).Hash -ne $archiveHash) {
            throw 'The local backend archive does not match the pinned snapshot.'
        }
        Install-VerifiedBackend $archive $backend
    }
    $helperPath = Join-Path $PSScriptRoot 'VerifiedTools.ps1'
    if ($PSVersionTable.PSVersion.Major -le 5) { $helperPath = [Management.Automation.WildcardPattern]::Escape($helperPath) }
    . $helperPath
    $environment = Join-Path $toolchain 'env.ps1'
    Initialize-VerifiedTools $toolchain (Join-Path $backend 'scripts/portable.ps1') $LauncherAssembly -ReadOnly:$Direct
    $python = Join-Path $toolchain 'python/python.exe'
    $identityJson = & $python -B -I (Join-Path $PSScriptRoot 'Inspect-Disc.py') $backend $discPath
    if ($LASTEXITCODE) { throw 'Disc inspection failed.' }
    if ($Mode -eq 'Inspect') {
        Write-Output $identityJson
        return
    }
    $identity = $identityJson | ConvertFrom-Json
    $game = $identity.runner_slot
    Write-Host "Sega Rally 2006 $($identity.serial) $($identity.version) ($($identity.video))"

    $env:MSYSTEM = 'MINGW64'
    $env:PS2_JOBS = [string]$Jobs
    & $environment -Quiet -Keep 'MSYSTEM', 'PS2_JOBS', 'PS2_GS', 'PS2_GPU_BACKEND', 'PS2_SDL_RENDERER', 'PS2_EE_LIVE_BG', 'PS2_LANGUAGE',
        'PS2_SCALE', 'PS2_ROAD_AF', 'PS2_MIP_FILTER', 'PS2_PREWARM_ULTRA', 'PS2_AUTO_SCALE', 'PS2_NO_VU_THREAD', 'PS2_EARLY_FIFO', 'PS2_DEFER_PRESENT', 'PS2_INTERP_RANGE', 'PS2_TILE_THREAD', 'PS2_GPU_SUBMIT_THREAD', 'PS2_GPU_LOW_POWER', 'PS2_PAD_PROFILE',
        'PS2_WHEEL_FFB', 'PS2_WHEEL_FFB_INVERT', 'PS2_HITCH_LOG', 'PS2_SDL_TIMING', 'SDL_RENDER_DRIVER', 'PS2_ONE_THREAD',
        'PS2_GS_NATIVE32', 'PS2_GS_NATIVE_TRIANGLES', 'PS2_GS_DECODE_SPRITE', 'PS2_GS_TILE_BOUNDS'
    $env:GIT_CEILING_DIRECTORIES = $setup
    $git = Join-Path $toolchain 'mingit/cmd/git.exe'
    # The previous release already has the GPU part of the shared patch.
    # Repair just the old generator before checking the full patch in reverse.
    $migration = Join-Path $root 'patches/vu1-migration.diff'
    try {
        $ErrorActionPreference = 'Continue'
        & $git -C $backend apply --check --no-index $migration 2>$null
        $needsMigration = $LASTEXITCODE -eq 0
    } finally {
        $ErrorActionPreference = 'Stop'
    }
    if ($needsMigration) {
        & $git -C $backend apply --no-index $migration
        if ($LASTEXITCODE) { throw 'Could not update the cached VU1 compiler.' }
    }
    $patches = @('ps2-native-recomp-v0.0.5-windows-setup.patch',
        'ps2-native-recomp-display.patch', 'ps2-native-recomp-vu1-setup-drain.patch', 'ps2-native-recomp-pad-pressure.patch',
        'ps2-native-recomp-racing-triggers.patch', 'ps2-native-recomp-depth-fifo.patch', 'ps2-native-recomp-wheel.patch',
        'ps2-native-recomp-wheel2-feedback.patch', 'ps2-native-recomp-vulkan-first.patch', 'ps2-native-recomp-z-audio-stall.patch',
        'ps2-native-recomp-z-audio-start.patch',
        'ps2-native-recomp-z-audio-tempo.patch',
        'ps2-native-recomp-z-audio-video-start.patch',
        'ps2-native-recomp-z-frame-timer.patch',
        'ps2-native-recomp-z-queue-memory.patch',
        'ps2-native-recomp-z-render-extent.patch',
        'ps2-native-recomp-z-capture-rgb.patch',
        'ps2-native-recomp-z-card-write.patch', 'ps2-native-recomp-z-picture-filters.patch',
        'ps2-native-recomp-z-sound-headroom.patch',
        'ps2-native-recomp-z-log-exit.patch',
        'ps2-native-recomp-z-queue-start.patch',
        'ps2-native-recomp-z-startup-draw.patch',
        'ps2-native-recomp-z-startup-arena.patch',
        'ps2-native-recomp-z-readback-limit.patch',
        'ps2-native-recomp-z-exact-gs-reads.patch',
        'ps2-native-recomp-z-batch-base-sprites.patch',
        'ps2-native-recomp-v0.0.5-gs-upload-cache-overlap.patch',
        'ps2-native-recomp-racing-key-card.patch',
        'ps2-native-recomp-z-quick-menu-audio.patch',
        'ps2-native-recomp-z-auto-scale.patch',
        'ps2-native-recomp-z-sdl-auto-scale.patch',
        'ps2-native-recomp-z-sustained-load.patch',
        'ps2-native-recomp-z-sample-spans.patch',
        'ps2-native-recomp-z-vram-scale.patch',
        'ps2-native-recomp-z-wide-camera.patch',
        'ps2-native-recomp-z-window-cadence.patch',
        'ps2-native-recomp-z-zz-display-queue.patch',
        'ps2-native-recomp-z-zz-fifo-overlap.patch',
        'ps2-native-recomp-z-zzz-vector-and-fields.patch',
        'ps2-native-recomp-z-zzzz-gamepad-buttons.patch',
        'ps2-native-recomp-z-zzzzz-live-camera-header.patch',
        'ps2-native-recomp-z-zzzzzz-achievements.patch',
        'ps2-native-recomp-z-zzzzzzz-mipmap-warmup.patch',
        'ps2-native-recomp-z-zzzzzzzz-arcade-pacing.patch',
        'ps2-native-recomp-z-zzzzzzzzz-audio-drain.patch',
        'ps2-native-recomp-z-zzzzzzzzzz-sdl-timing.patch',
        'ps2-native-recomp-z-zzzzzzzzzzz-gif-timing.patch',
        'ps2-native-recomp-z-zzzzzzzzzzz-axis.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzz-sdl-submit.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzz-arcade-overlap.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzzz-fifo-copy.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzzzz-stereo-bus.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzzzzz-vu0-returns.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzzzzzzz-scale-cache.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzzzzzzzzz-present-times.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzzzzzzzzzzzz-hud-samples.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzzzzzzzzzzzzz-vif-linear.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzzzzzzzzzzzzzz-bus-state.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzzzzzzzzzzzzzzzz-reduce-aa.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzzzzzzzzzzzzzzzzz-inline-depth.patch',
        'ps2-native-recomp-z-zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz-audio-pace.patch',
        'ps2-native-recomp-zz-card-snapshot.patch',
        'ps2-native-recomp-zz-depth-probe.patch',
        'ps2-native-recomp-zz-vu0-sums.patch',
        'ps2-native-recomp-zzz-scaled-depth.patch',
        'ps2-native-recomp-zzzz-depth-present.patch',
        'ps2-native-recomp-zzzzzz-vu0-exit.patch')

    # Later patches edit lines added by earlier ones. Check the stack in reverse
    # on private copies, leaving the installed sources intact even on failure.
    function Get-InstalledPatchCount {
        $paths = @($patches | ForEach-Object { Join-Path $root "patches/$_" })
        $files = @{}
        foreach ($path in $paths) {
            foreach ($line in [IO.File]::ReadLines($path)) {
                if ($line -match '^(?:\+\+\+ b|--- a)/([^\t]+)') {
                    $relative = $Matches[1]
                    if ($relative -match '(^|/)\.\.(/|$)|[:\\]|^/') { throw 'Invalid patch path.' }
                    $files[$relative] = $true
                }
            }
        }
        $stage = Join-Path $env:TEMP ([IO.Path]::GetRandomFileName())
        [void][IO.Directory]::CreateDirectory($stage)
        try {
            foreach ($relative in $files.Keys) {
                $source = Join-Path $backend $relative
                if (![IO.File]::Exists($source)) { continue }
                $target = Join-Path $stage $relative
                [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($target))
                [IO.File]::Copy($source, $target)
            }
            $ErrorActionPreference = 'Continue'
            for ($n = $paths.Count; $n -gt 0; $n--) {
                & $git -C $stage apply --reverse --check --no-index $paths[$n-1] 2>$null
                if ($LASTEXITCODE) { continue }
                $reverse = $paths[($n-1)..0]
                & $git -C $stage apply --reverse --no-index --whitespace=nowarn @reverse 2>$null
                if (!$LASTEXITCODE) { return $n }
                break
            }
            return 0
        } finally {
            [IO.Directory]::Delete($stage, $true)
        }
    }
    $installed = 0
    if (!$Direct -and [IO.File]::Exists((Join-Path $backend 'host/wheel_force.hpp'))) {
        $installed = Get-InstalledPatchCount
    }
    foreach ($patchName in $patches) {
        if ($installed -gt 0) { $installed--; continue }
        if ($Direct) { break }
        $patch = Join-Path $root "patches/$patchName"
        try {
            $ErrorActionPreference = 'Continue'
            & $git -C $backend apply --check --reverse --no-index $patch 2>$null
            $applied = $LASTEXITCODE -eq 0
            # The compact display path extends three older GPU hunks. Check
            # the full successor and any remaining files before skipping them.
            if (!$applied -and $patchName -in @('ps2-native-recomp-z-render-extent.patch',
                    'ps2-native-recomp-z-readback-limit.patch', 'ps2-native-recomp-z-zz-display-queue.patch')) {
                $fieldsPatch = Join-Path $root 'patches/ps2-native-recomp-z-zzz-vector-and-fields.patch'
                & $git -C $backend apply --check --reverse --no-index $fieldsPatch 2>$null
                $applied = $LASTEXITCODE -eq 0
                if ($applied -and $patchName -eq 'ps2-native-recomp-z-render-extent.patch') {
                    & $git -C $backend apply --check --reverse --no-index '--exclude=runtime/src/gs/gpu/gpu.cpp' $patch 2>$null
                    $applied = $LASTEXITCODE -eq 0
                }
            }
            # The SDL change replaces one condition in the original window hook.
            # The wide camera extends the display diagnostics and the SDL window hook.
            if (!$applied -and $patchName -eq 'ps2-native-recomp-display.patch') {
                $widePatch = Join-Path $root 'patches/ps2-native-recomp-z-wide-camera.patch'
                & $git -C $backend apply --check --reverse --no-index $widePatch 2>$null
                $applied = $LASTEXITCODE -eq 0
            }
            if (!$applied -and $patchName -eq 'ps2-native-recomp-z-auto-scale.patch') {
                $presentPatch = Join-Path $root 'patches/ps2-native-recomp-z-sdl-auto-scale.patch'
                & $git -C $backend apply --check --reverse --no-index $presentPatch 2>$null
                if ($LASTEXITCODE -eq 0) {
                    & $git -C $backend apply --check --reverse --no-index '--exclude=host/window.cpp' $patch 2>$null
                    $applied = $LASTEXITCODE -eq 0
                }
            }
            # The tempo patch extends the stall guard on a reused backend.
            if (!$applied -and $patchName -eq 'ps2-native-recomp-z-audio-stall.patch') {
                $tempoPatch = Join-Path $root 'patches/ps2-native-recomp-z-audio-tempo.patch'
                & $git -C $backend apply --check --reverse --no-index $tempoPatch 2>$null
                $applied = $LASTEXITCODE -eq 0
            }
            # The USB extension changes the window hooks made by both pad patches.
            if (!$applied -and $patchName -in @('ps2-native-recomp-racing-triggers.patch', 'ps2-native-recomp-wheel.patch')) {
                $feedbackPatch = Join-Path $root 'patches/ps2-native-recomp-wheel2-feedback.patch'
                & $git -C $backend apply --check --reverse --no-index $feedbackPatch 2>$null
                $applied = $LASTEXITCODE -eq 0
            }
            # Wheel support extends the trigger mapping in poll_port.
            if (!$applied -and $patchName -eq 'ps2-native-recomp-racing-triggers.patch') {
                $wheelPatch = Join-Path $root 'patches/ps2-native-recomp-wheel.patch'
                & $git -C $backend apply --check --reverse --no-index $wheelPatch 2>$null
                $applied = $LASTEXITCODE -eq 0
            }
        } finally {
            $ErrorActionPreference = 'Stop'
        }
        if (!$applied) {
            & $git -C $backend apply --no-index $patch
            if ($LASTEXITCODE) { throw "Could not apply $patchName to the pinned backend." }
        }
    }

    $runnerDirectory = Join-Path $backend "build/native-$game"
    $runner = Join-Path $runnerDirectory 'ps2run.exe'
    $ready = Join-Path $runnerDirectory '.sr06-ready'
    $discUnix = $discPath.Replace('\', '/')
    if (!(Test-Path -LiteralPath $ready -PathType Leaf) -or [IO.File]::ReadAllText($ready) -ne $runnerRevision -or
        !(Test-Path -LiteralPath $runner -PathType Leaf) -or
        !(Test-Path -LiteralPath (Join-Path $runnerDirectory 'SDL2.dll') -PathType Leaf)) {
        if ($Direct) { throw 'Run Prepare before launching this disc.' }
        Push-Location -LiteralPath $backend
        try {
            # Some launchers keep only the last lines of setup output.
            $buildTail = New-Object 'System.Collections.Generic.Queue[string]'
            $firstError = $null
            $buildExit = $null
            try {
                # Windows PowerShell tags native stderr as non-terminating errors.
                $ErrorActionPreference = 'Continue'
                $global:LASTEXITCODE = $null
                & (Join-Path $toolchain 'mingit/usr/bin/bash.exe') scripts/port.sh $game $discUnix --native-only --no-explore 2>&1 | ForEach-Object {
                    $line = $_.ToString()
                    Write-Host $line
                    $line = $line.Substring(0, [Math]::Min(2048, $line.Length))
                    if (!$firstError -and $line -match '(?i)error:|cmake error|^failed:|permission denied|no such file') {
                        $firstError = $line
                    }
                    if ($buildTail.Count -eq 100) { [void]$buildTail.Dequeue() }
                    $buildTail.Enqueue($line)
                }
                $buildExit = $LASTEXITCODE
            } finally { $ErrorActionPreference = 'Stop' }
            if ($buildExit -ne 0 -or !(Test-Path -LiteralPath $runner -PathType Leaf)) {
                if ($DataDirectory) {
                    try {
                        $logs = [IO.Directory]::CreateDirectory((Join-Path $DataDirectory 'logs')).FullName
                        $details = @("Build exit code $buildExit", $firstError) + $buildTail.ToArray()
                        [IO.File]::WriteAllLines((Join-Path $logs 'last-build-error.txt'), [string[]]$details)
                        Write-Host 'Build details saved to logs/last-build-error.txt. Remove personal paths before sharing.'
                    } catch { Write-Warning 'Could not save the build log.' }
                }
                throw 'Native runner build failed.'
            }
            [IO.File]::WriteAllText($ready, $runnerRevision)
        } finally {
            Pop-Location
        }
    }
    if (!$DataDirectory) { $DataDirectory = Join-Path $local 'player' }
    $player = [IO.Directory]::CreateDirectory([IO.Path]::GetFullPath($DataDirectory)).FullName
    $runtime = Join-Path $player "cache/$backendRevision/$game"
    $compiler = Join-Path $toolchain 'llvm-mingw/bin/clang++.exe'
    & (Join-Path $toolchain 'python/python.exe') -B -I (Join-Path $PSScriptRoot 'Run-PreparedWindows.py') --stage-runtime $compiler $runner
    if ($LASTEXITCODE) { throw 'Could not stage the Windows runner dependencies. Run setup again.' }
    if (!$Direct) {
        $warmOptions = @('--disc', $discPath, '--runner', $runner, '--compiler', $compiler,
            '--cache', $runtime, '--serial', $identity.serial, '--version', $identity.version)
        if ($Mode -eq 'Prepare') { $warmOptions += '--progress' }
        & $python -B -I (Join-Path $PSScriptRoot 'Warm-Stage.py') @warmOptions
        if ($LASTEXITCODE) { Write-Warning 'SR06 warm-up did not finish. Live compilation remains available.' }
    }
    if ($Mode -eq 'Prepare') {
        Write-Output 'progress 1.0 Ready to play'
        Write-Output $runner
        return
    }

    $lock.Dispose()
    $lock = $null
    $logs = [IO.Directory]::CreateDirectory((Join-Path $player 'logs')).FullName
    $env:PS2_EE_LIVE = Join-Path $runtime 'ee'
    $env:PS2_VU_LIVE = Join-Path $runtime 'vu'
    $env:PS2_VU_CXX = $compiler
    $env:PS2_EE_CXX = $compiler
    $env:PS2_EE_LIVE_REPEATED_INTERPRET = '1'
    if (!$env:PS2_LANGUAGE) { $env:PS2_LANGUAGE = '1' }
    if (!$Headless -and $VSync -ne 'Auto') {
        $env:PS2_PRESENT_MODE = if ($VSync -eq 'On') { 'fifo' } else { 'immediate' }
    }
    if (!$Headless -and !$Presentation) {
        $fallback = & $python -B -I (Join-Path $PSScriptRoot 'Run-PreparedWindows.py') --check-vulkan $logs $RenderScale
        if ($LASTEXITCODE -eq 0 -and $fallback -in @('SDL', 'SDL11')) {
            if ($fallback -eq 'SDL11' -and !$env:SDL_RENDER_DRIVER) {
                $env:SDL_RENDER_DRIVER = 'direct3d11'
                Write-Host 'Using the Direct3D 11 SDL driver for Low Spec or display recovery.'
            }
            Write-Host 'Using SDL presentation for Low Spec or Vulkan stall recovery. Use --presentation standard to override.'
            $Presentation = 'SDL'
        }
    }
    if (!$Headless -and $Presentation -eq 'SDL') {
        $env:PS2_SDL_RENDERER = '1'
        if ($VSync -ne 'Auto') {
            $env:SDL_RENDER_VSYNC = if ($VSync -eq 'On') { '1' } else { '0' }
        }
    } elseif ($Presentation -eq 'Standard') {
        $env:PS2_SDL_RENDERER = $null
    }
    $parallelSubmit = !$Headless -and $RenderScale -eq 'low-spec' -and $env:PS2_SDL_RENDERER -eq '1' -and
        (!$env:PS2_GPU_BACKEND -or $env:PS2_GPU_BACKEND -eq 'vulkan') -and $null -eq $env:PS2_GPU_SUBMIT_THREAD
    if ($RenderScale -in @('low-spec', 'low-spec-single')) {
        if ($RenderScale -eq 'low-spec-single' -and !$Headless) { $env:PS2_ONE_THREAD = '1' }
        $RenderScale = '1'
        $env:PS2_HW_CHECK_THREADS = '0'
        $env:PS2_NO_VU_THREAD = '1'
        $env:PS2_VU_LIVE_JOBS = '1'
        $env:PS2_EE_LIVE_JOBS = '1'
        if (!$WindowSize -and !$Fullscreen -and !$Headless) { $WindowSize = '640x480' }
    }
    if ($RoadFilter) { $env:PS2_ROAD_AF = if ($RoadFilter -eq 'off') { '0' } else { $RoadFilter } }
    if ($MipFilter) { $env:PS2_MIP_FILTER = $MipFilter }
    if ($RenderScale) {
        $env:PS2_AUTO_SCALE = if ($RenderScale -eq 'auto') { '1' } else { '0' }
        $env:PS2_SCALE = if ($RenderScale -eq 'auto') { '2' } else { $RenderScale }
    }
    # Match the prepared launcher for native-scale Arcade runs.
    if (!$Headless -and (!$env:PS2_SCALE -or $env:PS2_SCALE -eq '1') -and
        (!$env:PS2_AUTO_SCALE -or $env:PS2_AUTO_SCALE -eq '0') -and ($parallelSubmit -or $null -eq $env:PS2_NO_VU_THREAD)) {
        $available = [Environment]::ProcessorCount
        $current = [Diagnostics.Process]::GetCurrentProcess()
        try {
            $mask = $current.ProcessorAffinity.ToInt64()
            $available = [Convert]::ToString($mask, 2).Replace('0', '').Length
        } catch [ComponentModel.Win32Exception] {
            # Keep the system count if Windows cannot report affinity.
        } finally { $current.Dispose() }
        if ($parallelSubmit -and $available -ge 4) { $env:PS2_GPU_SUBMIT_THREAD = '1' }
        # Spend a spare worker on Vulkan submissions instead of VU1.
        if ($available -ge 4 -and $env:PS2_SDL_RENDERER -ne '1' -and
            (!$env:PS2_GPU_BACKEND -or $env:PS2_GPU_BACKEND -eq 'vulkan') -and
            $null -eq $env:PS2_NO_VU_THREAD -and $null -eq $env:PS2_GPU_SUBMIT_THREAD -and
            $null -eq $env:PS2_ONE_THREAD -and $env:PS2_EARLY_FIFO -ne '0') {
            $env:PS2_GPU_SUBMIT_THREAD = '1'
            $env:PS2_NO_VU_THREAD = '1'
        }
        if ($null -eq $env:PS2_NO_VU_THREAD -and ($env:PS2_SDL_RENDERER -eq '1' -or ($available -gt 0 -and $available -le 4))) {
            $env:PS2_NO_VU_THREAD = '1'
        }
    }
    if ($ControllerLayout) { $env:PS2_PAD_PROFILE = $ControllerLayout }
    if (!$Headless -and $RenderScale -in @('3', '4', '6', '8')) {
        if ($null -eq $env:PS2_TILE_THREAD) { $env:PS2_TILE_THREAD = '1' }
        if ($null -eq $env:PS2_GPU_SUBMIT_THREAD) { $env:PS2_GPU_SUBMIT_THREAD = '1' }
    }
    if (!$Headless -and $Presentation -eq 'SDL' -and !$env:PS2_HITCH_LOG) {
        if ($env:PS2_GPU_SUBMIT_THREAD -in @('1', '2')) {
            if (!$env:PS2_SDL_TIMING) { $env:PS2_SDL_TIMING = '1' }
        } else { $env:PS2_HITCH_LOG = '250' }
    }
    if ($WindowSize) { $env:PS2_WINDOW_SIZE = $WindowSize }
    if ($WideCamera) { $env:PS2_WIDE_CAMERA = "1" }
    $runnerArgs = @('--disc', $discUnix, '--game-dir', $player, '--no-record')
    if (!$Headless) { $runnerArgs += '--window' }
    if ($Fullscreen) { $runnerArgs += '--fullscreen' }
    if ($Widescreen -or $WideCamera) { $runnerArgs += '--widescreen' }
    $runnerArgs += if ($identity.video -eq 'PAL') { '--pal' } else { '--ntsc' }
    if (!$NoSave) { $runnerArgs += '--memcard', (Join-Path $player ("sr06-" + $identity.serial.ToLowerInvariant() + '.ps2')) }
    if ($FrameLimit) { $runnerArgs += '--frames', $FrameLimit.ToString() }
    if ($CaptureFrame) {
        $frames = [IO.Directory]::CreateDirectory((Join-Path $player 'frames')).FullName
        $runnerArgs += '--frames-dir', $frames, '--frame-every', '0'
        foreach ($frame in $CaptureFrame) { $runnerArgs += '--frame-at', $frame.ToString() }
    }
    foreach ($inputPress in $Press) { $runnerArgs += '--press', $inputPress }
    $started = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
    $log = Join-Path $logs "runner-$started.stderr.log"
    $argLine = $runnerArgs | ForEach-Object { '"' + ($_ -replace '(\\+)$', '$1$1') + '"' }
    Write-Host "Runner log: $log"
    # Start-Process interprets bracketed player and log paths as wildcards on Windows PowerShell.
    # Drain both pipes concurrently and keep the original UTF-8 bytes for diagnostics.
    $process = [Diagnostics.Process]::new()
    $stderr = $stdout = $null
    try {
        $info = $process.StartInfo
        $info.FileName = $runner
        $info.Arguments = $argLine -join ' '
        $info.WorkingDirectory = $player
        $info.UseShellExecute = $false
        $info.CreateNoWindow = $true
        $info.RedirectStandardError = $true
        $info.RedirectStandardOutput = $true
        $stderr = [IO.File]::Open($log, 'CreateNew', 'Write', 'ReadWrite')
        $stdout = [IO.File]::Open((Join-Path $logs "runner-$started.stdout.log"), 'CreateNew', 'Write', 'ReadWrite')
        [void]$process.Start()
        $errors = $process.StandardError.BaseStream.CopyToAsync($stderr)
        $output = $process.StandardOutput.BaseStream.CopyToAsync($stdout)
        $process.WaitForExit()
        [Threading.Tasks.Task]::WaitAll([Threading.Tasks.Task[]]@($errors, $output))
        $code = $process.ExitCode
    } finally {
        if ($stderr) { $stderr.Dispose() }
        if ($stdout) { $stdout.Dispose() }
        $process.Dispose()
    }
    if ($code) {
        Get-Content -LiteralPath $log -Tail 30 | Write-Host
        throw "The runner stopped with exit code $code."
    }
} finally {
    if ($discHandle) { $discHandle.Dispose() }
    if ($lock) { $lock.Dispose() }
    foreach ($key in [Environment]::GetEnvironmentVariables('Process').Keys) {
        if (!$priorEnvironment.ContainsKey($key)) { [Environment]::SetEnvironmentVariable($key, $null, 'Process') }
    }
    foreach ($key in $priorEnvironment.Keys) {
        [Environment]::SetEnvironmentVariable($key, $priorEnvironment[$key], 'Process')
    }
}
