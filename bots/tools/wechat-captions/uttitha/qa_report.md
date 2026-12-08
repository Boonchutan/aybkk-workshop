# "Uttitha" Reel, Chinese master: QA report (8 Dec 2026)

Master: `Uttitha ZH master.mp4`, 51,306,229 bytes (51.3 MB), 2160x3840, 30 fps, 1051 frames, 35.03 s,
HEVC Main10 (hvc1) HLG BT.2020 limited range, crf 16, audio stream copied bit for bit from the clean file.

## Sources
- English reference `Uttitha ig.mp4`: 1440x2560, 24 fps, 841 frames, HEVC Main10 HLG.
- Clean `Uttitha original.mp4`: 2160x3840, 30 fps, 1051 frames, HEVC Main10 HLG, 167 MB.
- Loudness: both -23.1 LUFS, peak -6.0 dBFS: audio copied, no gain.
- Time alignment: clean frame = 1.25 x reference frame from frame 0 (no offset); one continuous shot, no cuts.

## What the English does
- 14 captions, each cut on whole (no word-by-word build, no fade), back to back with no gaps, first one on from frame 0, last one to the end. No title.
- White bold sans with a dark drop shadow (down-right), no outline, centred at x = 0.5, at the top of the frame.
- Each caption sits at its own hand-placed height (ascender top 274 to 306 px in the 2560 frame); two-line line pitch 68 px.
- Caption white is at 10-bit Y 938-941 (HLG nominal peak).
- Read twice from full-size tone-mapped frames; both readings agreed word for word and on punctuation ("if...", "breathing..", "belly..").

## Checks on the master
| check | result |
|---|---|
| Caption change frames (visible, from the encoded file) | 92, 229, 297, 367, 435, 504, 572, 642, 709, 778, 847, 915, 984 = exactly the planned frames |
| Frames with no caption where one is planned | none |
| Caption pixels outside the caption band | none (max 0) |
| Timing vs English | every Chinese change 0 to 25 ms after the English one (never before); rule clean = ceil(1.25 x ref) |
| Caption white level | Y 939-941 (English 938-941) |
| Picture outside the captions vs clean | SSIM 0.9966, PSNR 53.5 dB |
| Audio | identical stream to the clean file; -23.1 LUFS, -6.0 dBFS |
| Stills of every caption next to the English (tone-mapped) | `master_last_0.jpg`, `master_last_1.jpg`: same place, same weight, nothing clipped |

The shared `qa_blocks.py` looks for a title in the top band and captions at the bottom (energy reel layout), so
on this reel it reports CHECK for the wrong zones. `../tools/qa_r3.py` is the same check moved to the top caption
band with no title: RESULT PASS (`qa_r3.log`).
