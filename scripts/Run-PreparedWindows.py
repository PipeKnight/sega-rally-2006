"""Launch the native Windows runner after Easy Setup has prepared the disc."""

import argparse
import hashlib
import os
import re
import statistics
import runpy
import struct
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path


BACKEND_REVISION = "157e1781de61c1b338986a8f6350024838c048f1"
RUNNER_REVISION = "setup-41"
BACKEND_ARCHIVE = "4548f2b3354bb7cd10a42e93b1769ac4d21f69a1f22037f41a8b12a3c146dc4e"  # SHA-256 of the pinned sources
PATCHES = Path(__file__).resolve().parents[1] / "patches"
PREPARE_FIRST = "Run --prepare with this disc before using --direct."
INSPECTOR = Path(__file__).with_name("Inspect-Disc.py")


def ensure_pthread_runtime(compiler, runner):
    """Retry transient Windows file locks, including a concurrent first launch."""
    for pause in (0.05, 0.1, 0.2, 0.4, 0.8):
        try:
            return stage_pthread_runtime(compiler, runner)
        except OSError as error:
            if not isinstance(error, PermissionError) and getattr(error, "winerror", None) not in (32, 33):
                raise
            time.sleep(pause)
    stage_pthread_runtime(compiler, runner)


def stage_pthread_runtime(compiler, runner):
    """Repair a cached MinGW runner using its own pinned toolchain."""
    source = compiler.with_name('libwinpthread-1.dll')
    target = runner.with_name(source.name)
    if target.is_file() and target.stat().st_size:
        return
    if not source.is_file() or not source.stat().st_size:
        raise OSError('Missing libwinpthread-1.dll in the LLVM-MinGW toolchain. '
                      'Restore the setup tools and run --prepare again.')
    # Keep partially written DLLs out of the loader search path.
    with tempfile.TemporaryDirectory(dir=runner.parent) as tmp:
        staged = Path(tmp) / source.name
        shutil.copyfile(source, staged)
        staged.replace(target)


def backend_name():
    """The folder of the patched sources, named as Get-BackendName in Backend.ps1 does it."""
    lines = [BACKEND_ARCHIVE + "\n"]
    for patch in sorted(PATCHES.glob("*.patch"), key=lambda path: path.name):
        lines.append(f"{hashlib.sha256(patch.read_bytes()).hexdigest()}  {patch.name}\n")
    return "backend-" + hashlib.sha256("".join(lines).encode()).hexdigest()[:12]


def identify(backend, disc):
    sys.path.insert(0, str(backend / "scripts"))
    from disc import Image

    inspector = runpy.run_path(str(INSPECTOR))
    image = Image(disc)
    with image.file:
        identity, elf = inspector["inspect"](image)
    return identity, inspector["runner_slot"](backend, identity, elf)


def report_video(log_path, requested):
    """Emit only known fields to launchers that collect console output."""
    # Do not forward arbitrary log lines, arguments, file paths or environment values.
    fields = {}
    if requested in ("1", "2", "3", "4", "6", "8", "auto", "low-spec", "low-spec-single"):
        fields["requested-scale"] = requested
    patterns = (
        ("window", rb"\[video\] requested [0-9]+x[0-9]+, SDL ([0-9]{1,5}x[0-9]{1,5}), .*"),
        ("viewport", rb"\[video\] surface [0-9]+x[0-9]+, viewport ([0-9.]{3,10}x[0-9.]{3,10}) at [0-9.,-]+, aspect (4:3|16:9|wide-camera)"),
        ("render", rb"\[video\] render ([1-468]x) ([0-9]{1,5}x[0-9]{1,5})"),
        ("api", rb"\[gpu\] graphics API: (Vulkan|Direct3D 12|D3D12|DX12|Metal|OpenGL)(?: .*)?"),
        ("auto-start", rb"\[video\] Auto scale starts at (2x)"),
        ("observed-switch", rb"\[gpu\] resolution scale switched to ([1-468]x)"),
        ("queue-error", rb"\[queue\] Startup (failed)\. Free some memory and restart the game\."),
        ("audio-dry", rb"\[audio\] the device got .*? the queue ran dry ([0-9]{1,9}) times? .*"),
    )
    try:
        # Keep post-run I/O bounded even for long sessions and verbose diagnostics.
        with log_path.open("rb") as stream:
            first = stream.read(65536)
            if len(first) == 65536:
                size = stream.seek(0, 2)
                stream.seek(max(65536, size - 65536))
                if size > 131072:
                    first = first.rpartition(b"\n")[0] + b"\n"
                    stream.seek(-1, 1)
                    if stream.read(1) != b"\n":
                        stream.readline(65536)
                first += stream.read(65536)
    except OSError:
        return
    # Restrict the summary to one observed resolution per scale.
    # Each entry describes sampled display updates, independent of animation FPS.
    cadence = {}
    for line in first.splitlines():
        if not line.startswith((b"[video]", b"[gpu]", b"[audio]", b"[queue]", b"[present]", b"[hitch]")) or len(line) > 512:
            continue
        # Report sampled stalls separately from cadence. A single multi-second
        # wait can disappear in a median. Never forward arbitrary status text.
        if line.startswith(b"[hitch]"):
            # Optional PS2_HITCH_LOG peaks can come from different frames.
            # Do not attribute an entire wait to the GPU or add the peaks.
            for keys, pattern in (
                (("poll",), rb"\[hitch\] SDL_PollEvent took ([0-9]{1,9}\.[0-9]) ms "
                            rb"\(it returned (?:nothing|an event), event type 0x[0-9a-f]{1,8}\)"),
                (("surface", "submit", "present"),
                 rb"\[hitch\] hand-over of a picture took [0-9]{1,9}\.[0-9] ms: flush [0-9]{1,9}\.[0-9], "
                 rb"waiting for the next screen picture ([0-9]{1,9}\.[0-9]), "
                 rb"submit ([0-9]{1,9}\.[0-9]), present ([0-9]{1,9}\.[0-9])"),
                (("frame",), rb"\[hitch\] frame [0-9]+ took ([0-9]{1,9}\.[0-9]) ms: waited for the window "
                             rb"thread [0-9]+\.[0-9] ms, for the sound [0-9]+\.[0-9] ms; the emulation thread "
                             rb"itself used [0-9]+\.[0-9] ms of CPU; sound queued [0-9]+ ms"),
            ):
                match = re.fullmatch(pattern, line)
                if match:
                    for part, raw in zip(keys, match.groups()):
                        key = f"sampled-{part}-ms"
                        if float(raw) >= 50 and float(raw) > float(fields.get(key, 0)):
                            fields[key] = raw.decode("ascii")
                    break
            continue
        if line.startswith(b"[present]"):
            stall = re.fullmatch(
                rb"\[present\] (?:getting the next screen picture: status [A-Za-z0-9_]+ after "
                rb"([0-9]{1,9}) ms \(problem [0-9]+\)|submitting and presenting a picture took "
                rb"([0-9]{1,9}) ms \(slow [0-9]+\))", line)
            if stall:
                key = "sampled-acquire-ms" if stall[1] else "sampled-submit-present-ms"
                delay = int(stall[1] or stall[2])
                if delay >= 100 and delay > int(fields.get(key, 0)):
                    fields[key] = str(delay)
            continue
        if line.startswith(b"[audio] the device got "):
            silence = re.search(rb"\(about ([0-9]{1,7}\.[0-9]{2}) s of silence in between\)", line)
            if silence and silence[1] != b"0.00":
                fields["audio-gap-total-s"] = silence[1].decode("ascii")
        if line.startswith(b"[audio] stretching:"):
            # A dry queue and a tempo correction are different symptoms.
            timing = re.fullmatch(
                rb"\[audio\] stretching: [0-9]{1,7}\.[0-9]{2} s of game sound played as "
                rb"[0-9]{1,7}\.[0-9]{2} s, ([0-9]{1,7}\.[0-9]{2}) s of that stretched "
                rb"\(slowest tempo x[0-9]{1,2}\.[0-9]{2}; ([0-9]{1,7}\.[0-9]{2}) s at the "
                rb"limit of x[0-9]{1,2}\.[0-9], where it runs dry like without stretching\)", line)
            if timing:
                for key, value in zip(("audio-stretched-s", "audio-limit-s"), timing.groups()):
                    if value != b"0.00":
                        fields[key] = value.decode("ascii")
            continue
        rate = re.fullmatch(
            rb"\[video\] cadence (50|60)Hz ([1-468]x) ([1-9][0-9]{0,4}x[1-9][0-9]{0,4}) ([0-9]{1,3}\.[0-9])", line)
        if rate:
            hz, scale, size, observed = (item.decode("ascii") for item in rate.groups())
            if scale not in cadence or cadence[scale][:2] != (hz, size):
                cadence[scale] = (hz, size, [])
            cadence[scale][2].append(float(observed))
            continue
        for key, pattern in patterns:
            match = re.fullmatch(pattern, line)
            if match:
                fields[key] = "/".join(item.decode("ascii") for item in match.groups())
                break
    for scale, (hz, size, samples) in sorted(cadence.items()):
        median = statistics.median(samples)
        fields[f"refresh-{scale}"] = f"{size}/{median:.1f}of{hz}Hz/n={len(samples)}"
        # Lowest sampled interval, not a frame-time percentile.
        if min(samples) < 0.85 * int(hz):
            fields[f"sampled-low-{scale}"] = f"{min(samples):.1f}"
    if fields:
        try:
            print("[report] " + " ".join(f"{key}={value}" for key, value in fields.items()), flush=True)
        except OSError:
            pass  # A closed launcher console must not change the runner status.


def recover_vulkan(logs, env, scale):
    """Select SDL for Low Spec or after a major native-scale Vulkan stall."""
    if scale not in ("1", "low-spec", "low-spec-single", None, ""):
        return False
    if not scale and (env.get("PS2_SCALE", "1") != "1" or env.get("PS2_AUTO_SCALE", "0") != "0"):
        return False
    backend = env.get("PS2_GPU_BACKEND", "").lower()
    if backend not in ("", "vulkan") or "PS2_SDL_RENDERER" in env:
        return False
    # In Low Spec, keep the Vulkan renderer but avoid the swapchain that
    # stalled before a prior log could trigger recovery on the next launch.
    if scale in ("low-spec", "low-spec-single"):
        return True
    try:
        # Runner names are timestamped. Retry standard output after eight sessions.
        recent = sorted(logs.glob("runner-*.stderr.log"), reverse=True)[:8]
    except OSError:
        return False
    for path in recent:
        try:
            if path.is_symlink() or not path.is_file():
                continue
            with path.open("rb") as stream:
                start = stream.read(65536)
                # The older Windows launcher could write redirected stderr as UTF-16.
                wide = start.startswith(b"\xff\xfe")
                if wide:
                    start = start.decode("utf-16", "ignore").encode()
                if b"[window] presenting through WebGPU" not in start:
                    continue
                api = re.search(rb"(?m)^\[gpu\] graphics API: Vulkan\b(.*)$", start)
                if not api or b"[video] render 1x " not in start:
                    continue
                if not backend and b"asked for by PS2_GPU_BACKEND" in api[1]:
                    continue
                # Check both ends of a long session without reading an unlimited file.
                size = stream.seek(0, 2)
                stream.seek(max(0, size - 524288))
                tail = stream.read(524288)
                if wide:
                    tail = tail.decode("utf-16-le", "ignore").encode()
        except OSError:
            continue
        stalls = re.finditer(
            rb"(?m)^\[present\] (?:submitting and presenting a picture took |"
            rb"getting the next screen picture: status [^\r\n]{1,60} after )([0-9]{1,9}) ms ",
            start + b"\n" + tail)
        # A newer clean standard run supersedes older stalls.
        return any(int(event[1]) >= 1000 for event in stalls)
    return False


def retry_sdl_driver(logs, env, scale=None):
    """Prefer D3D11 on multicore Low Spec, back off after a visible stall."""
    if "SDL_RENDER_DRIVER" in env:
        return False
    prefer_modern = scale == "low-spec" and available_processors() >= 4
    try:
        recent = sorted(logs.glob("runner-*.stderr.log"), reverse=True)[:8]
    except OSError:
        return False
    for path in recent:
        try:
            if path.is_symlink() or not path.is_file():
                continue
            with path.open("rb") as stream:
                header = stream.read(65536)
                wide = header.startswith(b"\xff\xfe")
                size = stream.seek(0, 2)
                stream.seek(max(0, size - 524288))
                tail = stream.read(524288)
        except OSError:
            continue
        if wide:
            header = header.decode("utf-16", "ignore").encode()
            tail = tail.decode("utf-16-le", "ignore").encode()
        driver = re.search(rb"(?m)^\[window\] SDL driver (direct3d(?:11)?), vsync flag [01]\r?$", header)
        if not driver:
            continue
        stalls = re.finditer(
            rb"(?m)^\[hitch\] SDL upload [0-9.]+ ms, draw [0-9.]+ ms, present ([0-9]{1,9})\.[0-9] ms, "
            rb"window flags 0x([0-9a-f]{1,8})\r?$", header + b"\n" + tail)
        # Ignore hidden and minimized windows. Let a clean D3D9 run reset history.
        stalled = any(int(ms) >= 1000 and not int(flags, 16) & 0x48 for ms, flags in
                      (match.groups() for match in stalls))
        if driver[1] == b"direct3d":
            return stalled
        if stalled:
            return False
    return prefer_modern


def available_processors():
    """Count the CPUs available to the Windows process, including affinity limits."""
    if sys.platform == "win32":
        import ctypes
        mask = ctypes.c_size_t()
        system = ctypes.c_size_t()
        kernel = ctypes.windll.kernel32
        if kernel.GetProcessAffinityMask(ctypes.c_void_p(-1), ctypes.byref(mask), ctypes.byref(system)) and mask.value:
            return bin(mask.value).count("1")
    return os.cpu_count() or 0


def refuse_second_start(card):
    """The running game holds a lock beside its memory card. A second game would get no card and could not save."""
    try:
        with open(f"{card}.lock", "r+b"):  # a file that a crash left behind can be opened
            pass
    except FileNotFoundError:
        pass
    except PermissionError:
        raise OSError("The game is already running. Close it before you start it again.") from None


def launch(args, disc, backend, identity, slot):
    runner_dir = backend / "build" / f"native-{slot}"
    runner = runner_dir / "ps2run.exe"
    ready = runner_dir / ".sr06-ready"
    compiler = args.SetupDirectory / "portable" / "llvm-mingw" / "bin" / "clang++.exe"
    if not all(path.is_file() for path in (runner, ready, runner_dir / "SDL2.dll", compiler)):
        raise OSError(PREPARE_FIRST)
    if ready.read_text(encoding="utf-8") != RUNNER_REVISION:
        raise OSError(PREPARE_FIRST)

    ensure_pthread_runtime(compiler, runner)

    player = args.DataDirectory
    logs = player / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    temp = args.SetupDirectory / "temp"
    temp.mkdir(parents=True, exist_ok=True)
    cache = player / "cache" / BACKEND_REVISION / slot
    env = os.environ.copy()
    env.update(TEMP=str(temp), TMP=str(temp), PS2_EE_LIVE=str(cache / "ee"),
               PS2_VU_LIVE=str(cache / "vu"), PS2_VU_CXX=str(compiler),
               PS2_EE_CXX=str(compiler), PS2_EE_LIVE_REPEATED_INTERPRET="1")
    if not env.get("PS2_LANGUAGE"):
        env["PS2_LANGUAGE"] = "1"
    if not args.Headless and args.VSync != "auto":
        env["PS2_PRESENT_MODE"] = "fifo" if args.VSync == "on" else "immediate"
    presentation = getattr(args, "Presentation", None)
    if not args.Headless and not presentation and recover_vulkan(logs, env, args.RenderScale):
        print("Using SDL presentation for Low Spec or Vulkan stall recovery. Use --presentation standard to override.")
        presentation = "sdl"
        if retry_sdl_driver(logs, env, args.RenderScale):
            env["SDL_RENDER_DRIVER"] = "direct3d11"
            print("Using the Direct3D 11 SDL driver for Low Spec or display recovery.")
    if not args.Headless and presentation == "sdl":
        env["PS2_SDL_RENDERER"] = "1"
    elif presentation == "standard":
        env.pop("PS2_SDL_RENDERER", None)
    if args.RenderScale in ("low-spec", "low-spec-single"):
        # Overlap Vulkan submissions with Arcade's CPU work. A separate
        # worker would compete for time on a two-thread laptop.
        if (args.RenderScale == "low-spec" and not args.Headless
                and env.get("PS2_SDL_RENDERER") == "1"
                and env.get("PS2_GPU_BACKEND", "").lower() in ("", "vulkan")
                and available_processors() >= 4):
            env.setdefault("PS2_GPU_SUBMIT_THREAD", "1")
        if args.RenderScale == "low-spec-single" and not args.Headless:
            env["PS2_ONE_THREAD"] = "1"
        env.update(PS2_AUTO_SCALE="0", PS2_SCALE="1", PS2_HW_CHECK_THREADS="0", PS2_NO_VU_THREAD="1",
                   PS2_VU_LIVE_JOBS="1", PS2_EE_LIVE_JOBS="1")
        if not (args.WindowSize or args.Fullscreen or args.Headless):
            env["PS2_WINDOW_SIZE"] = "640x480"
    elif args.RenderScale:
        env["PS2_AUTO_SCALE"] = "1" if args.RenderScale == "auto" else "0"
        env["PS2_SCALE"] = "2" if args.RenderScale == "auto" else args.RenderScale
    # At native scale Arcade waits on a small depth read every refresh.
    # On Vulkan spend the spare worker on submissions instead of VU1.
    if (not args.Headless and env.get("PS2_SCALE", "1") == "1"
            and env.get("PS2_AUTO_SCALE", "0") == "0" and "PS2_NO_VU_THREAD" not in env):
        cpus = available_processors()
        if (cpus >= 4 and env.get("PS2_SDL_RENDERER") != "1"
                and env.get("PS2_GPU_BACKEND", "").lower() in ("", "vulkan")
                and "PS2_GPU_SUBMIT_THREAD" not in env and "PS2_ONE_THREAD" not in env
                and env.get("PS2_EARLY_FIFO") != "0"):
            env["PS2_GPU_SUBMIT_THREAD"] = "1"
            env["PS2_NO_VU_THREAD"] = "1"
        elif env.get("PS2_SDL_RENDERER") == "1" or 0 < cpus <= 4:
            env["PS2_NO_VU_THREAD"] = "1"
    if args.ControllerLayout:
        env["PS2_PAD_PROFILE"] = args.ControllerLayout
    # button layouts of controllers that SDL does not know
    env.setdefault("PS2_PAD_LIST", str(Path(__file__).resolve().parents[1] / "third_party/gamecontrollerdb/gamecontrollerdb.txt"))
    # The game draws every second field half a line lower. The window shows both where they belong and mixes them only where the picture stands still. 0 switches it off.
    if not args.Headless:
        env.setdefault("PS2_FIELD_LINES", "1")
        env.setdefault("PS2_FIELD_MOTION", "1")
    if not args.Headless and presentation == "sdl" and getattr(args, "VSync", "auto") != "auto":
        env["SDL_RENDER_VSYNC"] = "1" if args.VSync == "on" else "0"
    if not args.Headless and args.RenderScale in ("3", "4", "6", "8"):
        env.setdefault("PS2_TILE_THREAD", "1")
        env.setdefault("PS2_GPU_SUBMIT_THREAD", "1")
    if not args.Headless and presentation == "sdl" and "PS2_HITCH_LOG" not in env:
        if env.get("PS2_GPU_SUBMIT_THREAD") in ("1", "2"):
            env.setdefault("PS2_SDL_TIMING", "1")
        else:
            env["PS2_HITCH_LOG"] = "250"
    if getattr(args, "RoadFilter", None):
        env["PS2_ROAD_AF"] = "0" if args.RoadFilter == "off" else args.RoadFilter
    if getattr(args, "MipFilter", None):
        env["PS2_MIP_FILTER"] = args.MipFilter
    if args.WindowSize:
        env["PS2_WINDOW_SIZE"] = args.WindowSize

    command = [str(runner), "--disc", disc.as_posix(), "--game-dir", str(player), "--no-record",
               "--pal" if identity["video"] == "PAL" else "--ntsc"]
    if not args.Headless:
        command.append("--window")
    if args.Fullscreen:
        command.append("--fullscreen")
    if getattr(args, "WideCamera", False):
        env["PS2_WIDE_CAMERA"] = "1"
    if args.Widescreen or getattr(args, "WideCamera", False):
        command.append("--widescreen")
    if not args.NoSave:
        card = player / f"sr06-{identity['serial'].lower()}.ps2"
        refuse_second_start(card)
        command.extend(("--memcard", str(card)))
    if args.FrameLimit:
        command.extend(("--frames", str(args.FrameLimit)))

    (player / "disc.txt").write_text(str(disc), encoding="utf-8")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    stderr_path = logs / f"runner-{stamp}.stderr.log"
    print(f"Sega Rally 2006 {identity['serial']} {identity['version']} ({identity['video']})")
    print(f"Runner log: logs/{stderr_path.name}", flush=True)
    with stderr_path.open("wb") as errors, (logs / f"runner-{stamp}.stdout.log").open("wb") as output:
        status = subprocess.run(command, cwd=player, env=env, stdin=subprocess.DEVNULL, stdout=output, stderr=errors,
                                creationflags=subprocess.CREATE_NO_WINDOW, check=False).returncode
    report_video(stderr_path, args.RenderScale)
    if status:
        print(f"The runner stopped with exit code {status}. See {stderr_path}.", file=sys.stderr)
        return 3
    return 0


def main():
    if len(sys.argv) in (3, 4) and sys.argv[1] == "--check-vulkan":
        if recover_vulkan(Path(sys.argv[2]), os.environ, sys.argv[3] if len(sys.argv) == 4 else None):
            print("SDL11" if retry_sdl_driver(Path(sys.argv[2]), os.environ, sys.argv[3] if len(sys.argv) == 4 else None) else "SDL")
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("Disc", "DataDirectory", "SetupDirectory"):
        parser.add_argument(f"-{path}", required=True, type=Path)
    for flag in ("Fullscreen", "Widescreen", "WideCamera", "Headless", "NoSave"):
        parser.add_argument(f"-{flag}", action="store_true")
    parser.add_argument("-WindowSize")
    parser.add_argument("-VSync", type=str.lower, choices=("auto", "on", "off"), default="auto")
    parser.add_argument("-Presentation", type=str.lower, choices=("standard", "sdl"))
    parser.add_argument("-RoadFilter", choices=("off", "2", "4"))
    parser.add_argument("-MipFilter", choices=("guest", "base", "blend"))
    parser.add_argument("-RenderScale", choices=("1", "2", "3", "4", "6", "8", "auto", "low-spec", "low-spec-single"))
    parser.add_argument("-ControllerLayout", choices=("classic", "racing-triggers", "wheel"))
    parser.add_argument("-FrameLimit", type=int, default=0)
    args = parser.parse_args()
    if args.WindowSize and not re.fullmatch(r"[0-9]{3,4}x[0-9]{3,4}", args.WindowSize):
        parser.error("Use a window size such as 1920x1080.")
    if not 0 <= args.FrameLimit <= 100000:
        parser.error("Frame limit must be between 0 and 100000.")

    backend = args.SetupDirectory / backend_name()
    disc = args.Disc.resolve()
    if not backend.is_dir():
        parser.exit(3, PREPARE_FIRST + "\n")
    try:
        identity, slot = identify(backend, disc)
    except (OSError, ValueError, struct.error) as error:
        parser.exit(2, f"SR06 disc inspection failed. {error}\n")
    try:
        return launch(args, disc, backend, identity, slot)
    except OSError as error:
        parser.exit(3, f"Windows direct launch failed. {error}\n")


if __name__ == "__main__":
    # Setup and direct play must work with the same private DLLs.
    if len(sys.argv) == 4 and sys.argv[1] == "--stage-runtime":
        try:
            ensure_pthread_runtime(Path(sys.argv[2]), Path(sys.argv[3]))
        except OSError as error:
            sys.exit(f"Windows runtime setup failed. {error}")
        sys.exit(0)
    sys.exit(main())
