#!/usr/bin/env python3
"""Build/run the optional macOS window recorder in an external task directory.

Native stdout JSONL and stderr stay attached to the caller. Compilation does not
request capture permission. Capture itself still requires normal OS/tool approval.
"""
import argparse
import contextlib
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().with_name("native_window_recorder.swift")
SKILL_ROOT = SOURCE.parent.parent
BUILD_VERSION = 1
COMMANDS = ("build", "probe", "list", "record", "help")


def digest(path):
    with Path(path).open("rb") as handle:
        value = hashlib.sha256()
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def within(path, parent):
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def external_path(value, kind="Build directory"):
    path = Path(value).expanduser().resolve()
    if within(path, SKILL_ROOT):
        raise ValueError(kind + " must be outside the active skill/shared source tree")
    # Also reject another installed skill or a symlink into one.
    if any((ancestor / "SKILL.md").is_file() for ancestor in (path, *path.parents)):
        raise ValueError(kind + " must not be inside an installed skill")
    return path


def generated_path(folder, relative):
    path = folder / relative
    if not within(path.resolve(), folder.resolve()):
        raise ValueError("Generated build path escapes --build-dir: " + str(path))
    return path


def host_architecture():
    if platform.system() != "Darwin":
        raise ValueError("Native window capture requires macOS 15 or newer")
    version = platform.mac_ver()[0]
    if not version or int(version.split(".")[0]) < 15:
        raise ValueError("Native window capture requires macOS 15 or newer")
    architecture = {"arm64": "arm64", "aarch64": "arm64", "x86_64": "x86_64", "AMD64": "x86_64"}.get(platform.machine())
    if architecture is None:
        raise ValueError("Unsupported host architecture: " + platform.machine())
    return architecture


def command_text(args):
    result = subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        if result.stderr:
            sys.stderr.write(result.stderr)
        raise ValueError("Command failed: " + " ".join(map(str, args)))
    return result.stdout.strip()


def sdk_identity(path):
    path = Path(path).expanduser().resolve()
    if not path.is_dir():
        raise ValueError("SDK directory does not exist: " + str(path))
    settings = [p for p in (path / "SDKSettings.json", path / "SDKSettings.plist") if p.is_file()]
    if not settings:
        raise ValueError("SDK has no SDKSettings metadata: " + str(path))
    return {"path": str(path), "settings_sha256": {p.name: digest(p) for p in settings}}


def sdk_candidates(explicit=None):
    if explicit:
        return [sdk_identity(explicit)]
    selected = Path(command_text(["/usr/bin/xcrun", "--sdk", "macosx", "--show-sdk-path"])).resolve()
    alternatives = []
    for path in selected.parent.glob("MacOSX*.sdk"):
        match = re.fullmatch(r"MacOSX(\d+(?:\.\d+)*)\.sdk", path.name)
        if match and int(match.group(1).split(".")[0]) >= 15:
            alternatives.append((tuple(map(int, match.group(1).split("."))), path.resolve()))
    paths = [selected] + [p for _, p in sorted(alternatives, reverse=True)]
    unique = list(dict.fromkeys(paths))
    return [sdk_identity(path) for path in unique]


def fingerprint(source, sdk, compiler, compiler_version, architecture):
    return {"build_version": BUILD_VERSION, "source_sha256": digest(source),
            "sdk": sdk, "compiler": str(compiler), "compiler_version": compiler_version,
            "target": architecture + "-apple-macosx15.0", "swift_language_version": "5"}


def cached_binary(binary, receipt, expected):
    try:
        saved = json.loads(receipt.read_text(encoding="utf-8"))
        return (saved["fingerprint"] == expected and binary.is_file()
                and os.access(binary, os.X_OK) and digest(binary) == saved["binary_sha256"])
    except (OSError, ValueError, KeyError, TypeError):
        return False


@contextlib.contextmanager
def build_lock(folder):
    import fcntl  # Only reached after the macOS platform check.
    folder.mkdir(parents=True, exist_ok=True)
    with generated_path(folder, ".build.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def build(build_dir, sdk=None, source=SOURCE):
    architecture = host_architecture()
    folder = external_path(build_dir)
    # Preserve the swiftc invocation name: it may be a symlink to swift-driver,
    # whose behavior depends on argv[0]. Resolving it breaks compilation.
    compiler = Path(command_text(["/usr/bin/xcrun", "--find", "swiftc"])).absolute()
    version = command_text([str(compiler), "--version"])
    candidates = sdk_candidates(sdk)
    binary, receipt = generated_path(folder, "native-window-recorder"), generated_path(folder, "build-receipt.json")
    requested_sdk = str(Path(sdk).expanduser().resolve()) if sdk else "auto"
    with build_lock(folder):
        # Reuse a previously compatible SDK when source/toolchain/SDK/binary all
        # still match. A changed source, SDK settings, compiler or target rebuilds.
        for candidate in candidates:
            expected = fingerprint(source, candidate, compiler, version, architecture)
            if cached_binary(binary, receipt, expected):
                saved = json.loads(receipt.read_text(encoding="utf-8"))
                return binary, {**saved, "reused": True}
        failures = []
        for candidate in candidates:
            expected = fingerprint(source, candidate, compiler, version, architecture)
            key = hashlib.sha256(json.dumps(expected, sort_keys=True).encode()).hexdigest()[:16]
            cache = generated_path(folder, Path("module-cache") / key)
            cache.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix="compile-", dir=folder) as temporary:
                compiled = Path(temporary) / "native-window-recorder"
                args = [str(compiler), "-sdk", candidate["path"], "-target", expected["target"],
                        "-parse-as-library", "-swift-version", "5", "-module-cache-path", str(cache),
                        "-o", str(compiled), str(Path(source).resolve())]
                sys.stderr.write("record_window: compiling with " + candidate["path"] + "\n")
                # Compiler diagnostics remain visible; never consume native events.
                completed = subprocess.run(args)
                if completed.returncode:
                    failures.append({"sdk": candidate, "exit_code": completed.returncode})
                    if sdk:
                        raise ValueError("Explicit SDK compilation failed; no SDK fallback was attempted")
                    continue
                if fingerprint(source, sdk_identity(candidate["path"]), compiler,
                               command_text([str(compiler), "--version"]), architecture) != expected:
                    raise ValueError("Build inputs changed during compilation; binary was not installed")
                if not compiled.is_file():
                    raise ValueError("Compiler returned success without an executable")
                compiled.chmod(compiled.stat().st_mode | 0o111)
                os.replace(compiled, binary)
                saved = {"fingerprint": expected, "requested_sdk": requested_sdk,
                         "binary_sha256": digest(binary), "binary": str(binary),
                         "failed_sdk_attempts": failures, "reused": False,
                         "capture_executed": False}
                temporary_receipt = generated_path(folder, "build-receipt.json.tmp")
                temporary_receipt.write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
                os.replace(temporary_receipt, receipt)
                return binary, saved
        raise ValueError("No available SDK compiled successfully; choose a compatible SDK explicitly with --sdk")


def parse_args(argv):
    # '--' is optional; when supplied, everything after it is native-only.
    head, tail = (argv[:argv.index("--")], argv[argv.index("--") + 1:]) if "--" in argv else (argv, None)
    for option in ("--build-dir", "--sdk"):
        if sum(x == option or x.startswith(option + "=") for x in head) > 1:
            raise ValueError("Duplicate wrapper option: " + option)
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--build-dir", required=True, help="External task directory for binary, module cache and build receipt")
    parser.add_argument("--sdk", help="Explicit macOS SDK directory; failed explicit builds never fall back")
    parser.add_argument("command", choices=COMMANDS)
    if tail is None:
        args, native = parser.parse_known_args(head)
    else:
        args, native = parser.parse_args(head), tail
    if args.command in ("build", "probe", "help") and native:
        raise ValueError(args.command + " accepts no native arguments")
    args.build_dir = external_path(args.build_dir)
    for index, value in enumerate(native):
        if value == "--out" and index + 1 < len(native):
            external_path(native[index + 1], "Recording output")
    return args, native


def main(argv=None):
    try:
        args, native = parse_args(list(sys.argv[1:] if argv is None else argv))
        binary, receipt = build(args.build_dir, args.sdk)
        if args.command == "build":
            print(json.dumps(receipt, indent=2))
            return 0
        sys.stderr.write("record_window: " + ("reusing" if receipt["reused"] else "built") + " " + str(binary) + "\n")
        sys.stderr.flush()
        sys.stdout.flush()
        # Preserve native exit status, SIGINT/SIGTERM lifecycle and both streams.
        os.execv(str(binary), [str(binary), args.command, *native])
    except (ValueError, OSError) as error:
        print("record_window: " + str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
