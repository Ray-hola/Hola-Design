# Native single-window recording for REMIX

Use when a permitted macOS player is readable but no usable media export exists.
This is the dynamic acquisition branch of [REMIX](remix.md), not a prerequisite
for original creation or static reconstruction. Existing local media can enter
at decoding/sampling. Other hosts use their permitted capture/export tool.

## Build and select the actual source

Requires macOS 15+, a compatible Swift toolchain/macOS SDK and the host's normal
screen-recording permission. `scripts/record_window.py` compiles bundled Swift
source into an explicitly supplied task-local build directory. No binary, cache,
recording or permission setting is written into the installed skill. Use `--sdk`
when the default SDK is incompatible with the installed Swift compiler; the
build receipt binds the selected SDK, compiler, architecture and source hash.

Resolve `SKILL_ROOT` to the active scene or generated consumer skill. In these
examples create `motion/build` and `motion/source` under the private task folder.

```sh
python3 "$SKILL_ROOT/scripts/record_window.py" --build-dir motion/build build
python3 "$SKILL_ROOT/scripts/record_window.py" --build-dir motion/build probe
python3 "$SKILL_ROOT/scripts/record_window.py" --build-dir motion/build list -- \
  --bundle com.google.Chrome --title 'Exact authorized window title'
```

Use an exact bundle plus unique window ID/title, then verify the intended tab,
player, document and window geometry through the permitted UI tool. A window ID
identifies a window, not a browser tab. Keep that tab and layout stable during
capture. The CLI does not press play or access the browser DOM.

## Calibrate the region, then record the sequence

An explicit whole-window calibration preview is limited to two seconds and
captures only the selected independent window. Compare its decoded first frame
with a candidate crop. Accept the crop only after seeing the intended boundaries,
included chart/code/text and excluded browser/sidebar landmarks. Output dimensions
alone cannot prove crop correctness. Recalibrate when window layout, tab, zoom or
size changes. Crop values are window-content-local points, not screen pixels or
unconverted browser CSS coordinates; log scale and browser chrome offsets.

```sh
python3 "$SKILL_ROOT/scripts/record_window.py" --build-dir motion/build record -- \
  --bundle com.google.Chrome --window-id WINDOW_ID --whole-window-preview \
  --duration 2 --out motion/source/window-calibration.mp4

# Replace the crop and ID with values actually calibrated for this window.
python3 "$SKILL_ROOT/scripts/record_window.py" --build-dir motion/build record -- \
  --bundle com.google.Chrome --window-id WINDOW_ID --crop X,Y,WIDTH,HEIGHT \
  --duration 90 --fps 30 --out motion/source/reference.mp4
```

Wait for the native `recording-started` event before the permitted operator
starts playback. Leave sufficient lead, complete source duration and tail.
Record actual start/middle/ended observations, player rate and UTC independently
of the recorder's timestamps. Preserve raw capture and receipt. Any viewing trim
is a separate derivative with input/output hashes and the actual trim interval.

The recorder uses an independent-window filter, no full-display fallback, no
audio/microphone and no pointer/click decorations. It initializes AppKit's event
pump without activating another app. The bounded surface queue is eight: a
previous three-surface configuration stalled at four stored frames despite a
long reported duration. This configuration fixed the tested host; always inspect
the actual file on another host. Do not lower acceptance to container duration.

Keep stdout consumed or redirect it to a fresh log so progress output cannot
block the recorder. Use unique output basenames; concurrent invocations sharing
a basename are unsupported. Normal completion waits for the writer to finalize.
Signals produce an interrupted receipt; failure/timeout may leave partial media.
None counts as a normally completed source capture.

## Decode the whole file before sampling

Use an existing ffmpeg executable from PATH or pass `--ffmpeg`. This read-only
helper does not install tools or launch a browser. Decoding uses `-xerror` so a
recoverable midstream decoding error cannot silently pass as complete decoding.

```sh
python3 "$SKILL_ROOT/scripts/inspect_recording.py" motion/source/reference.mp4 \
  --receipt motion/source/reference.mp4.receipt.json \
  --min-distinct-frames 20 --out motion/source/decode-review.json
```

With a native receipt, the helper requires a matching file SHA-256, normal
start/finish lifecycle, independent-window/no-display configuration, matching
decoded dimensions, no audio and a decoded timeline close to requested duration
(tolerance: the greater of one second or 2%). An explicit `--min-video-span`
can strengthen this bound. A 90-second container with only four initial frames
fails even without an explicit span flag. Without a native receipt, provide
task-appropriate duration bounds yourself; decode alone proves no source coverage.
`--timeout` adjusts the bounded decode time for larger media.

Choose a distinct-frame threshold for the expected activity; twenty is an example
for a moving tutorial, not a universal rule for static sources. The report includes
decoded frame count, distinct hashes, PTS span/gaps/duplicates, dimensions and file hash.
The decoder requests the demuxer time base to avoid rounding variable-rate
timestamps to average FPS. Its decoded output timeline can still normalize the
start or apply container edits; it is not native stored-sample PTS or player time.
Audio detection reads ffmpeg's stream listing; decoder success, span and frame
activity still do not identify the source, prove every short state was captured,
measure original media FPS or establish a dropped-frame rate.

Inspect source-bound entry/change/settled/exit keyframes, chart/code readability,
short transitions and the playback trace. Deliberate covered-window testing is
separate from programmatic background startup; minimized windows or background
tabs may stop updating. Do not infer those contexts from an ordinary window run.

## Continue into reconstruction and learning

Use [motion reconstruction](motion-reconstruction.md) to probe, extract overview
and dense transition frames, specify each element/property and compare matched
reconstruction captures. Read annotations and formulas before attempting to fit
their parameters. Keep CSS duration, demonstration speed, player rate and capture
PTS separate. Record declarations as actionable specifications and distinguish
them from measured motion and proposed completion behavior.

Retain source media privately; distribute helpers and instructions only. Bind
results through the existing evidence/journal contracts. Exit 0 from decoding
means the checked file properties passed, not visual coverage, reconstruction
fidelity, usability, transfer or LOOP acceptance.
