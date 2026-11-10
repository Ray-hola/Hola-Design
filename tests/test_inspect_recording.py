"""Decode/integrity regressions using generated local media; never captures UI."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "shared/scripts/inspect_recording.py"
spec = importlib.util.spec_from_file_location("inspect_recording", SCRIPT)
decoder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(decoder)
FFMPEG = os.environ.get("REMIX_FFMPEG") or shutil.which("ffmpeg")


class DecoderDependency(unittest.TestCase):
    def test_missing_explicit_tool_is_actionable(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "supply --ffmpeg"):
                decoder.find_ffmpeg(str(Path(folder) / "not-installed"))

    def test_help_needs_no_external_dependency(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


@unittest.skipUnless(FFMPEG, "Set REMIX_FFMPEG to an existing ffmpeg executable")
class RealLocalDecode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temporary.name).resolve()
        cls.silent, cls.audio = cls.root / "silent.mp4", cls.root / "audio.mp4"
        base = [FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                "testsrc2=size=96x64:rate=8:duration=1"]
        subprocess.run(base + ["-an", "-c:v", "libx264", str(cls.silent)], check=True, timeout=30)
        subprocess.run(base + ["-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                               "-c:v", "libx264", "-c:a", "aac", "-shortest", str(cls.audio)], check=True, timeout=30)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def receipt(self, path=None):
        path = path or self.silent
        return {"state": "recorded_and_first_frame_decoded_not_visually_verified",
                "display_capture_used": False, "source_filter": "desktopIndependentWindow",
                "output_pixels": [96, 64], "duration_requested_seconds": 1,
                "output_file": str(path), "output_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "events": [{"event": "recording-started"}, {"event": "recording-finished"}]}

    def test_real_silent_decode_and_hash_pass_without_claiming_visual_acceptance(self):
        result = decoder.inspect(self.silent, FFMPEG, self.receipt(), min_video_span=.9, min_distinct_frames=5)
        self.assertEqual(result["validation"], "passed", result["failures"])
        self.assertEqual(result["decoded_frames"], 8)
        self.assertEqual(result["audio_track_count"], 0)
        self.assertEqual(result["loop_acceptance"], "UNASSESSED")
        self.assertTrue(result["visual_source_coverage"].startswith("UNVERIFIED"))

    def test_long_native_duration_rejects_short_decoded_timeline_by_default(self):
        receipt = self.receipt(); receipt["duration_requested_seconds"] = 90
        result = decoder.inspect(self.silent, FFMPEG, receipt)
        self.assertEqual(result["validation"], "failed")
        self.assertGreater(result["receipt_min_video_span_seconds"], 80)
        self.assertTrue(any("Decoded video timeline" in x for x in result["failures"]))

    def test_missing_or_wrong_native_hash_is_rejected(self):
        for digest in [None, "0" * 64]:
            receipt = self.receipt(); receipt["output_sha256"] = digest
            result = decoder.inspect(self.silent, FFMPEG, receipt)
            self.assertEqual(result["validation"], "failed", digest)
            self.assertTrue(any("SHA-256" in x for x in result["failures"]))

    def test_audio_is_rejected_even_with_matching_hash_and_geometry(self):
        result = decoder.inspect(self.audio, FFMPEG, self.receipt(self.audio))
        self.assertEqual(result["validation"], "failed")
        self.assertEqual(result["audio_track_count"], 1)

    def test_corrupt_middle_sample_fails_even_with_intact_container_and_matching_hash(self):
        # Keep MP4 timing/index atoms and the first/last packets intact. Replace
        # one middle H.264 packet: tolerant decoding can skip it and exit zero.
        data = bytearray(self.silent.read_bytes())
        table = data.index(b"stsz")
        fixed = int.from_bytes(data[table + 8:table + 12], "big")
        count = int.from_bytes(data[table + 12:table + 16], "big")
        sizes = [fixed] * count if fixed else [
            int.from_bytes(data[table + 16 + 4 * i:table + 20 + 4 * i], "big") for i in range(count)]
        middle = count // 2
        self.assertGreater(middle, 0)
        self.assertLess(middle, count - 1)
        start = data.index(b"mdat") + 4 + sum(sizes[:middle])
        data[start:start + sizes[middle]] = b"\xff" * sizes[middle]
        broken = self.root / "broken-middle.mp4"
        broken.write_bytes(data)
        result = decoder.inspect(broken, FFMPEG, self.receipt(broken),
                                 min_video_span=.9, min_distinct_frames=5)
        self.assertEqual(result["validation"], "failed")
        self.assertNotEqual(result["full_decode_returncode"], 0)
        self.assertTrue(any("Full video decode failed" in x for x in result["failures"]))

    def test_interrupted_and_wrong_dimensions_are_rejected(self):
        receipt = self.receipt()
        receipt["state"] = "interrupted_recording_finalized_first_frame_decoded_not_visually_verified"
        receipt["output_pixels"] = [192, 128]
        result = decoder.inspect(self.silent, FFMPEG, receipt)
        self.assertEqual(result["validation"], "failed")
        self.assertTrue(any("normally finalized" in x for x in result["failures"]))
        self.assertTrue(any("dimensions" in x for x in result["failures"]))

    def test_fresh_report_only_preserves_prior_result(self):
        report = self.root / "existing-report.json"
        report.write_text('{"previous":"keep"}')
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.silent), "--ffmpeg", FFMPEG,
                                 "--out", str(report)], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(json.loads(report.read_text()), {"previous": "keep"})


if __name__ == "__main__":
    unittest.main()
