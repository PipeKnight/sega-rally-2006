"""Summarize one PS2_FRAME_LOG range and the matching whole-process audio log."""

import argparse
import json
import math
from pathlib import Path
import re
from statistics import median


def slowest_window(samples, count=60):
    """Keep contiguous intervals in trace order, including both endpoints."""
    if len(samples) < count:
        return None
    # PS2_FRAME_LOG prints hundredths of a millisecond. Use integral ticks
    # so a tie between two overlapping windows keeps the earlier one.
    ticks = [round(ms * 100) for _, ms in samples]
    largest = total = sum(ticks[:count])
    start = 0
    for i in range(count, len(ticks)):
        total += ticks[i] - ticks[i-count]
        if total > largest:
            largest = total
            start = i - count + 1
    if not largest:
        return None
    return {"first": samples[start][0], "last": samples[start+count-1][0],
            "refreshes_per_second": round(100000 * count / largest, 2)}


def summarize(frames, log, first=None, last=None, min_median_shapes=None):
    header = frames.readline().split()
    if header[:2] != ["frame", "wall_ms"] or header[5:6] != ["shapes"]:
        raise ValueError("Expected a PS2_FRAME_LOG file")
    samples = []
    shapes = []
    for line in frames:
        fields = line.split()
        if len(fields) != 8:
            raise ValueError("Incomplete frame row")
        number = int(fields[0])
        if (first is not None and number < first) or (last is not None and number > last):
            continue
        wall = float(fields[1])
        if not math.isfinite(wall) or wall < 0:
            raise ValueError("Invalid frame duration")
        if samples and number != samples[-1][0] + 1:
            raise ValueError("Missing or repeated frames")
        samples.append((number, wall))
        shapes.append(int(fields[5]))
    if (not samples or (first is not None and samples[0][0] != first)
            or (last is not None and samples[-1][0] != last)):
        raise ValueError("Requested range incomplete")
    middle = median(shapes)
    if min_median_shapes is not None and middle < min_median_shapes:
        raise ValueError(f"Only {middle} median shapes. Check for a menu or memory card prompt.")
    elapsed = sorted(ms for _, ms in samples)
    if not sum(elapsed):
        raise ValueError("No elapsed time")
    device = re.findall(
        r"the device got ([\d.]+) s of sound in ([\d.]+) s; the queue ran dry (\d+) times "
        r"\(about ([\d.]+) s of silence in between\), (\d+) samples dropped", log)
    if len(device) != 1:
        raise ValueError("Expected one completed audio session in the runner log")
    sound, real, dry, silence, dropped = device[0]
    stretches = re.findall(r"\[audio\] stretching: [^\n]*?, ([\d.]+) s of that stretched", log)
    if len(stretches) > 1:
        raise ValueError("Multiple audio stretch summaries")
    return {
        "session_diagnostics": {
            "auto_prepared": "[gpu] Auto scale prepared native programs" in log,
            "auto_reused": "[gpu] Auto scale reused native programs" in log,
            "switches": re.findall(r"resolution scale switched to ([1-4]x)", log),
            "logged_disc_waits_ms": [float(x) for x in re.findall(
                r"\[hitch\] disc read of [^\n]*? took ([\d.]+) ms", log)],
        },
        "range": {
            "median_shapes": middle,
            "first": samples[0][0], "last": samples[-1][0], "intervals": len(samples),
            "refreshes_per_second": round(1000 * len(samples) / sum(elapsed), 2),
            "slowest_60_intervals": slowest_window(samples),
            "p95_ms": elapsed[math.ceil(0.95 * len(samples)) - 1],
            "p99_ms": elapsed[math.ceil(0.99 * len(samples)) - 1],
            "max_ms": elapsed[-1], "worst_frame": max(samples, key=lambda x: x[1])[0],
            "over_50_ms": sum(ms > 50 for ms in elapsed),
            "over_100_ms": sum(ms > 100 for ms in elapsed),
        },
        "whole_session_audio": {
            "game_s": float(sound), "wall_s": float(real), "underruns": int(dry),
            "stretched_s": float(stretches[0]) if stretches else None,
            "silence_s": float(silence), "samples_dropped": int(dropped),
            "reported_frames": [int(n) for n in re.findall(r"sound ran dry at frame (\d+)", log)],
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("--first", type=int)
    parser.add_argument("--last", type=int)
    parser.add_argument("--min-median-shapes", type=int,
                        help="Reject low-complexity captures using a known driving reference.")
    args = parser.parse_args()
    try:
        with args.frames.open(encoding="ascii") as file:
            report = summarize(file, args.log.read_text(encoding="utf-8", errors="replace"),
                               args.first, args.last, args.min_median_shapes)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
