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

    def test_missing_evidence_is_not_a_pass(self):
        for numbers, log in [([2, 4], self.log), ([2, 3], self.log),
                             ([2, 3, 4], ""), ([2, 3, 4], self.log * 2)]:
            with self.assertRaises(ValueError):
                summarize(self.frames(numbers), log, 2, 4)
