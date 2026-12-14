"""Verify disc revisions and warm-up isolation without game data."""

import importlib.util
import os
from pathlib import Path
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
                                    compiler="compiler", runner="runner", disc="my disc.iso", progress=False)
        self.suffix = ".dll" if os.name == "nt" else ".so"

    def compile(self, command, work, env, log):
        card = Path(command[command.index("--memcard") + 1])
        self.assertEqual(card.parent, work)
        self.assertEqual(work.parent, self.args.cache)
        self.assertFalse(card.exists())
        self.assertNotIn("PS2_PAD_SCRIPT", env)
        self.assertNotIn("PS2_AUDIO_DUMP", env)
        card.write_bytes(b"throwaway profile")
        cache = Path(env["PS2_VU_LIVE"])
        self.assertEqual(cache.parent, work)
        cache.mkdir()
        (cache / ("00000001-example" + self.suffix)).write_bytes(b"test")
        frames = int(command[command.index("--frames") + 1])
        log.write_text(f"stopped after {frames} frames", encoding="ascii")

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

    def test_unknown_revision_skips_automated_input(self):
        self.args.version = "7.93"
        with patch.object(stage, "run_bounded") as run:
            stage.warm(self.args)
            run.assert_not_called()
        self.assertFalse(self.args.cache.exists())

    def test_incomplete_run_never_marks_cache_ready(self):
        def incomplete(command, work, env, log):
            self.compile(command, work, env, log)
            log.write_text("stopped early", encoding="ascii")

        with patch.object(stage, "run_bounded", side_effect=incomplete):
            with self.assertRaises(OSError):
                stage.warm(self.args)
        self.assertFalse(list(self.args.cache.glob(".easy-setup-*")))
        self.assertFalse(list(self.base.rglob("*.ps2")))
