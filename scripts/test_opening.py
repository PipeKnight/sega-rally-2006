"""Verify disc revisions and warm-up isolation without game data."""

import contextlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location("warm_stage", Path(__file__).with_name("Warm-Stage.py"))
stage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stage)


class OpeningCache(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        serial, version = next(iter(stage.SETUP_INPUT))
        self.args = SimpleNamespace(cache=self.base / "cache", serial=serial, version=version,
                                    compiler="compiler", runner=self.base / "runner", disc="my disc.iso", progress=False)
        self.args.runner.write_bytes(b"runner")
        self.suffix = ".dll" if os.name == "nt" else ".so"

    def compile(self, command, work, env, log, limit=0):
        self.assertEqual("--frames-dir" in command, self.args.progress)
        self.assertEqual(limit, 13000 if self.args.progress else 0)
        card = Path(command[command.index("--memcard") + 1])
        self.assertEqual(card.parent, work)
        self.assertEqual(work.parent, self.args.cache)
        self.assertFalse(card.exists())
        self.assertNotIn("PS2_PAD_SCRIPT", env)
        self.assertNotIn("PS2_AUDIO_DUMP", env)
        self.assertEqual(Path(env["PS2_VU0_RECORD"]), work / "vu0")
        self.assertEqual(env["PS2_THREADS"], "0")
        self.assertEqual(env["PS2_VU_LIVE_DRAIN"], "1")
        card.write_bytes(b"throwaway profile")
        cache = Path(env["PS2_VU_LIVE"])
        self.assertEqual(cache.parent, work)
        cache.mkdir()
        (cache / ("00000001-example" + self.suffix)).write_bytes(b"test")
        frames = int(command[command.index("--frames") + 1])
        log.write_text(f"stopped after {frames} frames", encoding="ascii")

    @unittest.skipUnless(os.name == "posix", "stops the game with a signal")
    def test_the_setup_says_how_far_the_unseen_start_is(self):
        # A game that draws 1000 pictures between two looks. Every look takes 20 seconds.
        def run(limit, looks):
            work = self.base / "work"
            (work / "pictures").mkdir(parents=True, exist_ok=True)
            now, seen = [0], []

            def wait(process, timeout=None):
                if timeout is None:
                    return 0
                now[0] += timeout
                seen.append(timeout)
                if len(seen) > looks:
                    return 0
                (work / f"pictures/frame_{len(seen) * 1000:05d}.ppm").touch()
                raise subprocess.TimeoutExpired("runner", timeout)

            with patch.object(stage.subprocess.Popen, "wait", wait), patch.object(stage.time, "monotonic", lambda: now[0]), \
                    patch.object(stage.os, "killpg", create=True) as kill, contextlib.redirect_stdout(io.StringIO()) as out:
                try:
                    stage.run_bounded(["true"], work, dict(os.environ), self.base / "log", limit)
                except subprocess.TimeoutExpired:
                    self.assertTrue(kill.called)
                    return "stopped", now[0], out.getvalue().splitlines()
            return "finished", len(list((work / "pictures").iterdir())), out.getvalue().splitlines()

        end, pictures, said = run(13000, 13)
        self.assertEqual((end, pictures, len(said)), ("finished", 1, 13))  # the pictures before the newest one are deleted
        self.assertEqual(said[0], "progress 0.91 Playing the start of the game unseen, picture 1000 of 13000, 20 s")
        self.assertEqual(said[-1], "progress 0.98 Compiling the last programs, 260 s")
        self.assertEqual(run(13000, 99)[:2], ("stopped", 900))  # a quarter of an hour is the end in any case
        self.assertEqual(run(0, 99), ("stopped", 900, []))  # a build step has no pictures

    def test_old_opening_replays_grid_once_in_disposable_profile(self):
        self.args.cache.mkdir()
        vu = self.args.cache / "vu"
        vu.mkdir()
        old = vu / ("00000001-old" + self.suffix)
        old.write_bytes(b"old")
        previous = self.args.cache / f".easy-setup-opening-v2-{self.args.version}"
        previous.write_text(stage.runner_stamp(self.args.runner) + "\nvu/" + old.name + "\n")
        self.args.progress = True
        with patch.object(stage, "run_bounded", side_effect=self.compile) as run, contextlib.redirect_stdout(io.StringIO()):
            stage.warm(self.args)
            stage.warm(self.args)
        run.assert_called_once()
        command = run.call_args.args[0]
        self.assertIn("10650:cross:2200", command)
        self.assertEqual(command[command.index("--frames") + 1], "13000")
        self.assertEqual(old.read_bytes(), b"old")
        self.assertFalse(list(self.base.rglob("*.ps2")))

    def test_interrupted_repair_preserves_manual_driver_and_clears_marker(self):
        with patch.object(stage, "run_bounded", side_effect=self.compile):
            stage.warm(self.args)
        cache = self.args.cache
        marker, = cache.glob(".easy-setup-*")
        next((cache / "vu").glob("*")).write_bytes(b"")
        with patch.dict(os.environ, PS2_GPU_BACKEND="vulkan"):
            with patch.object(stage, "run_bounded", side_effect=OSError("test failure")) as run:
                with self.assertRaises(OSError):
                    stage.warm(self.args)
                self.assertEqual(run.call_args.args[2]["PS2_GPU_BACKEND"], "vulkan")
        self.assertFalse(marker.exists())
        self.args.progress = True  # a start would go on without it, see test_one_attempt.py
        with patch.object(stage, "run_bounded", side_effect=self.compile) as run:
            stage.warm(self.args)
            stage.warm(self.args)
            self.assertEqual(run.call_count, 1)
        self.assertTrue(marker.exists())

    def test_isolated_cache_repair_and_reuse(self):
        with patch.dict(os.environ, PS2_PAD_SCRIPT="external", PS2_AUDIO_DUMP="external"):
            with patch.object(stage, "run_bounded", side_effect=self.compile) as run:
                stage.warm(self.args)
                stage.warm(self.args)
                self.assertEqual(run.call_count, 1)
                self.assertEqual(list(self.base.rglob("*.ps2")), [])
                next((self.args.cache / "vu").glob("*" + self.suffix)).unlink()
                stage.warm(self.args)
                self.assertEqual(run.call_count, 2)

    def test_vu0_build_is_slot_local_and_recovers_failed_link(self):
        backend = self.base / "native backend"
        build = backend / "build" / "native-example"
        build.mkdir(parents=True)
        runner = build / "ps2run"
        runner.write_bytes(b"working")
        tool = backend / "build" / "tools" / ("vurecomp.exe" if os.name == "nt" else "vurecomp")
        tool.parent.mkdir()
        tool.touch()
        generated = backend / "generated" / "example"
        generated.mkdir(parents=True)
        (generated / "vu1_table.cpp").touch()
        work = self.base / "work"
        (work / "vu0").mkdir(parents=True)

        def fail_link(command, cwd, env, log):
            if command[0] == str(tool):
                self.assertEqual(command[1:], ["-", str(generated), "--vu0-dir", str(work / "vu0")])
                return
            self.assertIn(str(build), command)
            runner.write_bytes(b"broken")
            raise OSError("link failed")

        with patch.object(stage, "run_bounded", side_effect=fail_link) as run:
            stage.compile_vu0(runner, work, {}, self.args.cache)
            run.assert_not_called()
            (work / "vu0" / "entry.bin").touch()
            with self.assertRaisesRegex(OSError, "link failed"):
                stage.compile_vu0(runner, work, {}, self.args.cache)
            self.assertEqual(run.call_count, 2)
            self.assertEqual(runner.read_bytes(), b"working")

    def test_rebuilt_runner_refreshes_cache_without_replacing_existing_vector_code(self):
        def prepared(command, work, env, log, limit=0):
            self.compile(command, work, env, log)
            with log.open("a", encoding="ascii") as output:
                output.write("\n[vu] compiled in: 0 VU1 programs, 12 VU0 programs\n")

        with patch.object(stage, "run_bounded", side_effect=prepared) as run:
            with patch.object(stage, "compile_vu0") as translate:
                stage.warm(self.args)
                self.args.runner.write_bytes(b"new local build")
                stage.warm(self.args)
                self.assertEqual(run.call_count, 2)
                translate.assert_not_called()

    def test_unknown_revision_skips_automated_input(self):
        self.args.version = "7.93"
        with patch.object(stage, "run_bounded") as run:
            stage.warm(self.args)
            run.assert_not_called()
        self.assertFalse(self.args.cache.exists())

    def test_incomplete_run_never_marks_cache_ready(self):
        def incomplete(command, work, env, log, limit=0):
            self.compile(command, work, env, log)
            log.write_text("stopped early", encoding="ascii")

        with patch.object(stage, "run_bounded", side_effect=incomplete):
            with self.assertRaises(OSError):
                stage.warm(self.args)
        self.assertFalse(list(self.args.cache.glob(".easy-setup-*")))
        self.assertFalse(list(self.base.rglob("*.ps2")))
