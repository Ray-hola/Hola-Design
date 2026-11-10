# Video production: from message to editable sequence

Use for a product film, explainer, title sequence or comparable authored video.
This extends the linear branch; the existing task contract and LOOP own acceptance.
Original creation can start here without reconstructing a reference or finding an
asset. Replication and new learning use scoped REMIX.

## Decide cheaply before expensive rendering

Read the actual brief/product first: message, audience, essential claims, existing
visual language, available states, delivery format and content rights. A fictional
concept can use authored artwork; showing an existing product requires accurate
evidence of that product. A film of a click is not proof that the application works.

Make a feature/message-to-shot map. Each shot names what the viewer learns, its
subject, needed source state, motion mechanism and reading/settling budget. A
styleframe can test typography, material and composition before a full render;
it does not test motion. Choose original shots whenever a recipe does not serve
the message. Repetition can establish a motif; repetition without new meaning is
a candidate to remove, not an automatic ban on repeated techniques.

Build a frame timeline after the direction is clear. If supplied music determines
the edit, inspect its structure before fixing cuts. Otherwise establish content
pace first. Record decisions and continue within existing authorization; use
collaborative checkpoints only when the user requested that mode or input is needed.

## Select a mechanism by its information relationship

| Relationship | Useful mechanism | What must survive adaptation |
| --- | --- | --- |
| A parameter causes visible change | One scalar drives geometry, measurements and readout | Same value and frame basis; meaningful range; no lagging annotations |
| A statement needs supporting evidence | A stationary reading hold, then evidence/word relay | Correct pairing, settled focus, no unreadable old/new word collision |
| A chapter changes while its page remains still | A geometric wipe or segmented flip | Both faces registered to the same page; settled handoff without residual seams |
| The viewer needs context and detail of a page | A camera over page-space texture and overlays | Consistent CSS/pixel coordinates and focal anchor; essential content survives framing |
| A short clip must span a longer shot | Explicit trimmed playback and bounded overlap | Shot-relative duration, complementary audio levels where applicable, actual end/seam inspection |

These are conditional starting points. Preserve a selected reference's tested
relationships; adapt content, layout, font, color and duration to the new task.
Separate required constraints from the source author's preferences, example
numbers and experimental choices. A universal hold duration, mandatory serif or
fixed maximum number of impacts does not follow from one author's product films.

For an indexed library, resolve card AND variant to the exact implementation,
dependencies and preview. Record the revision/hash of each. Read comments and
known pitfalls. An older Gallery video can differ from current source in duration,
visuals and choreography: retain both observations, choose and state the actual
reconstruction target, and never claim equality merely because their names match.
Inventoried cards are not automatically rendered, reviewed or accepted assets.

## Capture and compose in a declared coordinate system

For real-page work preserve the page texture, relevant element cutouts/backplate
and geometry table from the same frozen state. Record viewport, CSS coordinates,
capture scale, page height and loaded fonts. A 2x image does not make its layout
coordinates 2x. Wait for actual content/readiness rather than assume a timeout
proves loading. Capture only states needed by the shot map.

In a flat camera, a page point `(cx, cy)` can map to canvas center `(W/2,H/2)` via
`translate(W/2-cx*z, H/2-cy*z) scale(z)` with origin at zero. Put page annotations
inside the same transform; put editorial captions in screen space deliberately.
Tilted/perspective variants need their own rasterization and framing checks.
Check source resolution and rasterization before attributing blurry text to depth
of field. Inspect the smallest actual essential text at the exported resolution.

## Keep time and audio provenance separate

Render state as a pure function of frame/time with seeded variation where needed.
Store shot, caption, transition and sound tables once; derive their render and
edit manifests from that source. Convert seconds to target frames at the boundary,
not repeatedly between stages. Source FPS, composition FPS, clip-local time and
output time are different bases; changing FPS may change spring behavior.

For supplied music, distinguish detected transients, fitted beat grid and intended
accents. Check half/double tempo ambiguity and drift; variable-tempo music may need
segments rather than a single grid. Timing alignment does not require every beat
to shake the camera. Reading, contrast and the intended energy curve decide which
beats receive movement. Numeric analysis supplements actual listening.

Align a sound's meaningful attack/selected peak, not necessarily its file start:
`start = target + measured_output_offset - (source_peak - trim)`.
Keep source analysis unchanged and output compensation separate. Remeasure the
rendered mix after changing timing, codec, trimming or render pipeline; do not
assume an encoder offset or a universal perceptual tolerance. A sample peak is
not true peak/LUFS, nor always the semantic attack. Inspect audibility, clipping,
tail length and voice masking in the actual film, not just the source waveform.

Keep project-local fixed audio with source/author, exact license, file kind, hash
and processing history. A downloaded preview is not the original lossless file.
Use the user's chosen sound where specified; a particular repository's audio
provider is not a universal sourcing requirement. When useful, derive music and
music-free variants from one timeline while preserving the intended SFX. Silence
is valid when intentional; do not certify sound design from silent visual tests.

## Editable delivery has levels

Declare whether delivery includes parameterized source, an operating editor, or a
native editing-app project. A JSON manifest alone does not establish a working
editor. A baked shot can support trimming and speed changes while its internal
typography/camera remains uneditable. Preserve this distinction in the handoff.

Expose useful content/brand parameters without maintaining another schedule.
If duration changes are supported, demonstrate their actual end/exit behavior.
Compare imported/decomposed renders with the original at shot boundaries,
transitions and captions; a single opening frame is insufficient. Exercise save,
reload and export in the target editor before claiming native editability.

## Review the actual sequence

Inspect complete playback plus boundary/detail frames, meaningful holds, masks,
text changes, foreground/background continuity and exported resolution/FPS/duration.
If silence means no audio track, inspect streams as well as listening: a default
render may contain silent AAC and a slightly longer container. Use the renderer's
mute option or a verified video-preserving remux; check decoded-frame equality
when removing an unwanted track. Video frame duration and container duration are
different measurements.
Realtime preview and offline rendering can fail differently; validate both when
both are promised. A contact sheet does not prove playback cadence. Hashes and
successful decoding do not prove visual quality. Compare worthwhile variants,
retain objections and recheck affected scope after repairs using the existing LOOP.

## Study provenance

This synthesis was informed by [Video Shotcraft at pinned commit
3ac67b75](https://github.com/Vincentwei1021/video-shotcraft/tree/3ac67b75dd0b3bc2fd807c17f6b7ce35373eef3d),
especially its pipeline, shot recipes/demo implementations, music/sound guidance
and editable-workbench/native-export documentation. The upstream repository is
[Apache-2.0](https://github.com/Vincentwei1021/video-shotcraft/blob/3ac67b75dd0b3bc2fd807c17f6b7ce35373eef3d/LICENSE),
not MIT. This document is a conditional synthesis, not installation of that skill
or independent verification of every advertised card/export. Directly reused or
adapted code/assets need file-level provenance, modification notices and applicable
license material. Keep source-specific records and rendered acceptance in the asset
library/task package rather than expanding this guide into a second asset catalog.
