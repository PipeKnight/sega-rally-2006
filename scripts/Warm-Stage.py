"""Prepare local EE, VU0 and VU1 caches from the player's SR06 disc."""

import argparse
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path


PICTURE_EVERY = 100


def pictures_drawn(work):
    # The way into the race says nothing for minutes. Its pictures show how far it is. Only the newest one stays: they are large.
    pictures = sorted((work / "pictures").glob("frame_*.ppm"), key=lambda file: (len(file.name), file.name))
    for old in pictures[:-1]:
        try:
            old.unlink()
        except OSError:
            pass  # still open on Windows, gone with the folder
    return int(re.sub(r"\D", "", pictures[-1].stem) or 0) if pictures else 0


def step(drawn, limit, seconds):
    """What the player reads meanwhile. The last programs are still compiled after the last picture."""
    drawn = min(drawn, limit)
    doing = f"Playing the start of the game unseen, picture {drawn} of {limit}" if drawn + PICTURE_EVERY <= limit else "Compiling the last programs"
    return 0.90 + 0.08 * drawn / limit, f"{doing}, {seconds} s"


def run_bounded(command, work, env, log, limit=0):
    """Stop a program that takes more than a quarter of an hour. With a number of pictures it is the game, and the setup tells how far it is."""
    windows = os.name == "nt"
    with log.open("wb") as output, subprocess.Popen(
        command, cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=output,
        stderr=subprocess.STDOUT, start_new_session=not windows,
        creationflags=subprocess.CREATE_NO_WINDOW if windows else 0,
    ) as process:
        try:
            start = time.monotonic()
            while True:
                left = start + 900 - time.monotonic()
                try:
                    status = process.wait(timeout=min(20, left) if limit else left)
                    break
                except subprocess.TimeoutExpired:
                    if not limit or left <= 20:
                        raise
                    print("progress %.2f %s" % step(pictures_drawn(work), limit, int(time.monotonic() - start)), flush=True)
        except subprocess.TimeoutExpired:
            if windows:
                subprocess.run(
                    [str(Path(os.environ["SystemRoot"]) / "System32" / "taskkill.exe"),
                     "/PID", str(process.pid), "/T", "/F"],
                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW, check=False,
                )
                if process.poll() is None:
                    process.kill()
            else:
                os.killpg(process.pid, signal.SIGKILL)
            raise
        if status:
            raise subprocess.CalledProcessError(status, command[0])


# The Japanese system-data prompts accept Circle. Arcade accepts Cross.
# This sequence is only a cache primer. Disc acceptance is independent of it.
SETUP_INPUT = {
    ("SLPM-66212", "1.00"): (13000, "--ntsc", (
        "630:left:12", "850:circle:12", "1650:start:12", "2150:circle:12",
        "2420:left:12", "2640:circle:12", "2900:left:12", "3090:circle:12",
        "3650:circle:12", "4060:start:12", "4350:start:12", "4600:circle:12",
        "4900:circle:12", "5300:circle:12", "5630:circle:12", "5980:circle:12",
        "6280:circle:12", "6640:circle:12", "6850:start:12", "7400:right:10",
        "7710:cross:12", "8150:cross:12", "8600:cross:12", "9100:cross:12",
        "9500:cross:12", "10050:cross:12", "10550:cross:12",
        # Accelerate past the grid. The stationary opening misses one of
        # Arcade's VU1 programs, leaving it to compile during the first race.
        "10650:cross:2200",
    )),
}


def compile_vu0(runner, work, env, cache):
    """Compile only VU0 entries recorded during this isolated setup run."""
    recordings = work / "vu0"
    if not any(recordings.glob("*.bin")):
        return
    build = runner.parent
    backend = build.parent.parent
    if not build.name.startswith("native-") or build.parent.name != "build":
        raise OSError("Unrecognized native build directory")
    generated = backend / "generated" / build.name[len("native-"):]
    tool = backend / "build" / "tools" / ("vurecomp.exe" if os.name == "nt" else "vurecomp")
    if not generated.is_dir() or not tool.is_file():
        raise OSError("Missing local vector compiler or generated sources")
    run_bounded([str(tool), "-", str(generated), "--vu0-dir", str(recordings)],
                work, env, cache / "vu0-translate.log")
    if not (generated / "vu1_table.cpp").is_file():
        raise OSError("Missing generated vector table")

    # Reconfigure the source glob and relink this slot only. Keep the existing
    # runner usable if compilation or linking fails.
    backup = build / (runner.name + ".before-vu0")
    shutil.copy2(runner, backup)
    try:
        run_bounded(["cmake", "--build", str(build), "--target", "ps2run", "--parallel", "3"],
                    work, env, cache / "vu0-build.log")
        if not runner.is_file() or not runner.stat().st_size:
            raise OSError("Missing runner after VU0 build")
    except BaseException:
        backup.replace(runner)
        raise
    backup.unlink()


def runner_stamp(runner):
    info = runner.stat()
    return f"runner {info.st_size} {info.st_mtime_ns}"


def warm(args):
    if (args.serial, args.version) not in SETUP_INPUT:
        return
    cache = args.cache
    marker = cache / f".easy-setup-opening-v3-{args.version}"
    if marker.is_file():
        try:
            files = marker.read_text(encoding="ascii").splitlines()
        except UnicodeError:
            files = []
        same_build = bool(files) and files.pop(0) == runner_stamp(args.runner)
        types = {file.partition("/")[0] for file in files}
        if same_build and "vu" in types and all(
            re.fullmatch(r"(ee|vu)/[0-9a-f]{8}-[A-Za-z0-9_.-]+", file)
            and (cache / file).is_file()
            and (file.endswith(".mark") or (cache / file).stat().st_size > 0) for file in files
        ):
            return
        marker.unlink(missing_ok=True)

    # One attempt that failed or was cut off must not hold up every start of the game. Only a new setup or another runner tries again.
    stamp = args.runner.stat()
    attempt = f"{args.runner} {stamp.st_size} {stamp.st_mtime_ns}"
    tried = cache / ".opening-tried"
    if not args.progress and tried.is_file() and tried.read_text(encoding="utf-8", errors="replace") == attempt:
        print("The opening was not prepared completely last time. The game compiles the rest while it runs. A new setup tries again.", flush=True)
        return
    cache.mkdir(parents=True, exist_ok=True)
    tried.write_text(attempt, encoding="utf-8")

    if args.progress:
        print("progress 0.90 Preparing opening code caches", flush=True)
    cache.mkdir(parents=True, exist_ok=True)
    log = cache / "easy-setup-warmup.log"
    with tempfile.TemporaryDirectory(prefix="warmup-", dir=cache) as directory:
        work = Path(directory)
        env = {name: value for name, value in os.environ.items()
               if not name.upper().startswith(("PS2_", "SDL_"))}
        if os.environ.get("PS2_GPU_BACKEND"):
            env["PS2_GPU_BACKEND"] = os.environ["PS2_GPU_BACKEND"]
        (work / "vu0").mkdir()
        (work / "pictures").mkdir()
        env.update(
            PS2_VU0_RECORD=str(work / "vu0"),
            PS2_EE_LIVE=str(work / "ee"), PS2_VU_LIVE=str(work / "vu"),
            PS2_EE_CXX=str(args.compiler), PS2_VU_CXX=str(args.compiler),
            PS2_EE_LIVE_BG="0", PS2_EE_LIVE_QUICK="off",
            PS2_EE_LIVE_REPEATED_INTERPRET="1",
            PS2_VU_LIVE_DRAIN="1",
            # The pinned threaded headless runner calls std::_Exit before the
            # VU drain. Use its normal return path during setup so the worker
            # releases its log and finishes linking before temporary cleanup.
            PS2_LANGUAGE="1", PS2_THREADS="0", TEMP=directory, TMP=directory, TMPDIR=directory,
        )

        # Navigate with an empty profile in a disposable guest. All game data comes from the DVD.
        limit, mode, presses = SETUP_INPUT[args.serial, args.version]
        command = [str(args.runner), "--disc", str(args.disc), "--game-dir", directory,
                   "--no-record", "--memcard", str(work / "temporary.ps2"),
                   mode, "--frames", str(limit)]
        if args.progress:
            command.extend(("--frames-dir", str(work / "pictures"), "--frame-every", str(PICTURE_EVERY)))
        for press in presses:
            command.extend(("--press", press))
        run_bounded(command, work, env, log, limit if args.progress else 0)
        suffix = ".dll" if os.name == "nt" else ".so"
        libraries = {kind: sorted((work / kind).glob(f"????????-*{suffix}")) for kind in ("ee", "vu")}
        output = log.read_text(encoding="utf-8", errors="replace")
        if (not libraries["vu"] or any(not item.stat().st_size for batch in libraries.values() for item in batch)
                or f"stopped after {limit} frames" not in output):
            raise OSError("The setup run did not produce a complete VU cache.")

        written = []
        for kind, generated in libraries.items():
            destination = cache / kind
            destination.mkdir(exist_ok=True)
            # EE whole-window markers prevent another whole-window build for the same overlay.
            if kind == "ee":
                generated += sorted((work / kind).glob("????????-whole-*.mark"))
            for file in generated:
                target = destination / file.name
                if not target.is_file() or target.stat().st_size == 0:
                    file.replace(target)
                written.append(target.relative_to(cache).as_posix())
        # A rebuilt cache or another player profile can share a compiled runner.
        # Only unknown entries are recorded, so replacing its table would lose
        # all previously compiled programs.
        if not re.search(r"compiled in: \d+ VU1 programs, [1-9]\d* VU0 programs", output):
            compile_vu0(args.runner, work, env, cache)
        written.insert(0, runner_stamp(args.runner))
        complete = work / marker.name
        complete.write_text("\n".join(written) + "\n", encoding="ascii")
        complete.replace(marker)
        tried.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("disc", "runner", "compiler", "cache"):
        parser.add_argument("--" + path, required=True, type=lambda value: Path(value).resolve())
    parser.add_argument("--serial", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--progress", action="store_true")
    try:
        warm(parser.parse_args())
    except (OSError, UnicodeError, subprocess.SubprocessError) as error:
        print(f"SR06 warm-up did not finish. Live compilation remains available. {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
