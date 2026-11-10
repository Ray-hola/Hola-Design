"""External build/cache boundaries and optional noncapturing native CLI checks."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("record_window", ROOT / "shared/scripts/record_window.py")
recorder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recorder)


class ExternalNativeBuild(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.source = self.root / "source.swift"
        self.source.write_text("source-v1")
        self.sdk = self.root / "SDK.sdk"
        self.sdk.mkdir()
        (self.sdk / "SDKSettings.json").write_text('{"Version":"26.5"}')
        self.folder = self.root / "task output"
        self.calls = []

    def command_text(self, args):
        return str(self.root / "swiftc") if "--find" in args else "Swift fixture 6.3"

    def compile(self, args):
        self.calls.append(args)
        Path(args[args.index("-o") + 1]).write_bytes(b"executable-" + recorder.digest(self.source).encode())
        return SimpleNamespace(returncode=0)

    @contextlib.contextmanager
    def fake_build(self, compiler=None, candidates=None):
        with mock.patch.object(recorder, "host_architecture", return_value="arm64"), \
             mock.patch.object(recorder, "command_text", side_effect=self.command_text), \
             mock.patch.object(recorder, "sdk_candidates", side_effect=lambda _: candidates or [recorder.sdk_identity(self.sdk)]), \
             mock.patch.object(recorder.subprocess, "run", side_effect=compiler or self.compile), \
             contextlib.redirect_stderr(io.StringIO()):
            yield

    def test_build_reuses_only_matching_source_sdk_and_binary(self):
        with self.fake_build():
            binary, first = recorder.build(self.folder, source=self.source)
            _, cached = recorder.build(self.folder, source=self.source)
            self.assertTrue(cached["reused"])
            self.assertEqual(len(self.calls), 1)
            self.source.write_text("source-v2")
            _, changed = recorder.build(self.folder, source=self.source)
            self.assertNotEqual(first["fingerprint"], changed["fingerprint"])
            binary.write_bytes(b"tampered")
            recorder.build(self.folder, source=self.source)
            (self.sdk / "SDKSettings.json").write_text('{"Version":"26.6"}')
            recorder.build(self.folder, source=self.source)
        self.assertEqual(len(self.calls), 4)
        for args in self.calls:
            self.assertTrue(recorder.within(Path(args[args.index("-o") + 1]), self.folder))
            self.assertTrue(recorder.within(Path(args[args.index("-module-cache-path") + 1]), self.folder))
            self.assertEqual(args[args.index("-target") + 1], "arm64-apple-macosx15.0")

    def test_swiftc_symlink_invocation_name_is_preserved(self):
        driver = self.root / "swift-driver"
        driver.write_text("fixture")
        (self.root / "swiftc").symlink_to(driver)
        with self.fake_build():
            recorder.build(self.folder, source=self.source)
        self.assertEqual(self.calls[0][0], str(self.root / "swiftc"))

    def test_changed_source_during_compile_is_not_installed(self):
        def changing(args):
            result = self.compile(args)
            self.source.write_text("changed while compiling")
            return result
        with self.fake_build(compiler=changing), self.assertRaisesRegex(ValueError, "inputs changed"):
            recorder.build(self.folder, source=self.source)
        self.assertFalse((self.folder / "native-window-recorder").exists())
        self.assertFalse((self.folder / "build-receipt.json").exists())

    def test_auto_sdk_failure_falls_back_but_explicit_failure_does_not(self):
        bad = self.root / "Bad.sdk"
        bad.mkdir()
        (bad / "SDKSettings.json").write_text("{}")
        candidates = [recorder.sdk_identity(bad), recorder.sdk_identity(self.sdk)]
        def compiler(args):
            if args[args.index("-sdk") + 1] == str(bad):
                self.calls.append(args)
                return SimpleNamespace(returncode=1)
            return self.compile(args)
        with self.fake_build(compiler=compiler, candidates=candidates):
            _, result = recorder.build(self.folder, source=self.source)
            self.assertEqual(len(result["failed_sdk_attempts"]), 1)
            with self.assertRaisesRegex(ValueError, "Explicit SDK"):
                recorder.build(self.root / "explicit", sdk=bad, source=self.source)
        self.assertEqual(len(self.calls), 3)

    def test_skill_and_symlink_build_locations_are_rejected(self):
        skill = self.root / "installed-skill"
        skill.mkdir()
        (skill / "SKILL.md").write_text("fixture")
        alias = self.root / "alias"
        alias.symlink_to(skill, target_is_directory=True)
        for folder in [skill / "build", alias / "build", recorder.SKILL_ROOT / "build"]:
            with self.subTest(folder=folder), self.assertRaises(ValueError):
                recorder.external_path(folder)
        self.assertFalse((skill / "build").exists())

    def test_generated_cache_cannot_escape_build_dir_through_symlink(self):
        outside = self.root / "elsewhere"
        outside.mkdir()
        self.folder.mkdir()
        (self.folder / "module-cache").symlink_to(outside, target_is_directory=True)
        with self.fake_build(), self.assertRaisesRegex(ValueError, "escapes --build-dir"):
            recorder.build(self.folder, source=self.source)
        self.assertEqual(self.calls, [])
        self.assertEqual(list(outside.iterdir()), [])

    def test_native_arguments_keep_exact_title_and_path_with_spaces(self):
        raw = ["record", "--build-dir", str(self.folder), "--", "--bundle", "org.example.browser",
               "--title", "An exact title with spaces", "--crop", "1,2,30,40", "--duration", "2",
               "--out", str(self.root / "recording with spaces.mp4")]
        options, native = recorder.parse_args(raw)
        self.assertEqual(options.command, "record")
        self.assertEqual(native, raw[raw.index("--") + 1:])
        with mock.patch.object(recorder, "build", return_value=(self.root / "binary", {"reused": True})), \
             mock.patch.object(recorder.os, "execv") as execute, contextlib.redirect_stderr(io.StringIO()):
            recorder.main(raw)
        execute.assert_called_once_with(str(self.root / "binary"), [str(self.root / "binary"), "record", *native])

    def test_duplicate_wrapper_options_and_installed_media_output_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            recorder.parse_args(["build", "--build-dir", str(self.folder), "--build-dir", str(self.root)])
        with self.assertRaisesRegex(ValueError, "outside"):
            recorder.parse_args(["record", "--build-dir", str(self.folder), "--", "--out", str(recorder.SKILL_ROOT / "private.mp4")])

    def test_non_macos_fails_before_build_directory_creation(self):
        with mock.patch.object(recorder.platform, "system", return_value="Linux"), self.assertRaisesRegex(ValueError, "macOS"):
            recorder.build(self.folder, source=self.source)
        self.assertFalse(self.folder.exists())

    def test_host_architecture_selects_arm_and_intel_without_capture(self):
        with mock.patch.object(recorder.platform, "system", return_value="Darwin"), \
             mock.patch.object(recorder.platform, "mac_ver", return_value=("15.0", (), "")):
            for machine, expected in [("arm64", "arm64"), ("x86_64", "x86_64")]:
                with mock.patch.object(recorder.platform, "machine", return_value=machine):
                    self.assertEqual(recorder.host_architecture(), expected)


@unittest.skipUnless(os.environ.get("RECORD_WINDOW_BINARY"), "Set RECORD_WINDOW_BINARY to an externally built native executable")
class NativeArguments(unittest.TestCase):
    def test_fourteen_nonrecording_cli_cases(self):
        binary = Path(os.environ["RECORD_WINDOW_BINARY"]).resolve()
        with tempfile.TemporaryDirectory() as folder:
            out = str(Path(folder) / "new.mp4")
            base = ["record", "--bundle", "org.example.browser", "--title", "TEST TITLE",
                    "--duration", "2", "--out", out]
            long = base.copy(); long[long.index("--duration") + 1] = "3"
            cases = [
                ("no command", [], "Expected probe", False),
                ("unfiltered list", ["list"], "--bundle is required", False),
                ("duplicate", ["list", "--bundle", "x", "--bundle", "x"], "Unknown, duplicate", False),
                ("list option", ["list", "--bundle", "x", "--fps", "30"], "list accepts only", False),
                ("no crop mode", base, "Specify exactly one", False),
                ("no target", ["record", "--bundle", "x", "--crop", "1,1,2,2", "--duration", "2", "--out", out], "requires exact --title", False),
                ("bad crop", base + ["--crop", "1,2,3"], "requires finite", False),
                ("NaN", base + ["--crop", "1,2,nan,3"], "requires finite", False),
                ("negative", base + ["--crop", "-1,0,20,20"], "origin must be nonnegative", False),
                ("two modes", base + ["--crop", "1,1,20,20", "--whole-window-preview"], "Specify exactly one", False),
                ("fps", base + ["--crop", "1,1,20,20", "--fps", "0"], "--fps must be integer", False),
                ("whole duration", long + ["--whole-window-preview"], "limited to 2 seconds", False),
                ("help", ["help"], "No display capture", True),
            ]
            for name, args, text, success in cases:
                with self.subTest(name=name):
                    result = subprocess.run([str(binary), *args], text=True, capture_output=True, timeout=20)
                    self.assertEqual(result.returncode == 0, success, result.stderr)
                    self.assertIn(text, result.stdout)
            Path(out).write_text("generated overwrite test fixture, not video")
            result = subprocess.run([str(binary), *base, "--crop", "1,1,20,20"], text=True, capture_output=True, timeout=20)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("refusing overwrite", result.stdout)


if __name__ == "__main__":
    unittest.main()
