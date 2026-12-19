import io
import unittest

from race_metrics import summarize


class RaceMetricsTests(unittest.TestCase):
    log = ("the sound ran dry at frame 5\n"
           "the device got 0.30 s of sound in 0.32 s; the queue ran dry 1 times "
           "(about 0.02 s of silence in between), 0 samples dropped")

    def frames(self, numbers):
        return io.StringIO("frame wall_ms cpu_ms wait_window_ms wait_sound_ms shapes interpreted audio_ms\n"
                           + "".join(f"{n} {n * 10} 0 0 0 1 0 16\n" for n in numbers))

    def test_range_uses_elapsed_time_and_keeps_whole_session_audio(self):
        report = summarize(self.frames(range(2, 6)), self.log, 2, 3)
        self.assertEqual(report["range"]["refreshes_per_second"], 40)
        self.assertEqual(report["range"]["p95_ms"], 30)
        self.assertEqual(report["whole_session_audio"]["reported_frames"], [5])

    def test_reject_menu_trace_when_driving_is_required(self):
        with self.assertRaisesRegex(ValueError, "memory card"):
            summarize(self.frames([2, 3, 4]), self.log, min_median_shapes=1000)

    def test_slowest_window_and_stretch_are_separate(self):
        extra = "\n[audio] stretching: 2.00 s of game sound played as 2.10 s, 0.31 s of that stretched"
        report = summarize(self.frames(range(1, 64)), self.log + extra, 2, 62)
        window = report["range"]["slowest_60_intervals"]
        self.assertEqual(window, {"first": 3, "last": 62, "refreshes_per_second": 3.08})
        self.assertEqual(report["whole_session_audio"]["stretched_s"], 0.31)
        short = summarize(self.frames(range(1, 60)), self.log)
        self.assertIsNone(short["range"]["slowest_60_intervals"])
        self.assertIsNone(short["whole_session_audio"]["stretched_s"])
        with self.assertRaisesRegex(ValueError, "Multiple audio"):
            summarize(self.frames(range(1, 61)), self.log + extra + extra)

    def test_session_diagnostics(self):
        log = self.log + ("\n[gpu] Auto scale prepared native programs\n"
                          "[gpu] Auto scale reused native programs\n"
                          "[gpu] resolution scale switched to 1x\n"
                          "[hitch] disc read of 16 sectors at sector 123 (0.0 MB) took 590.0 ms\n")
        session = summarize(self.frames([2, 3]), log)["session_diagnostics"]
        self.assertTrue(session["auto_prepared"] and session["auto_reused"])
        self.assertEqual(session["switches"], ["1x"])
        self.assertEqual(session["logged_disc_waits_ms"], [590.0])

    def test_missing_evidence_is_not_a_pass(self):
        for numbers, log in [([2, 4], self.log), ([2, 3], self.log),
                             ([2, 3, 4], ""), ([2, 3, 4], self.log * 2)]:
            with self.assertRaises(ValueError):
                summarize(self.frames(numbers), log, 2, 4)
