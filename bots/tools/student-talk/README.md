# Student talk video tools (after-class talk, 12 Dec 2026)

A short, fun, welcoming edit of students talking after a led class, for WeChat. No student names in this folder:
the plan (who says what) lives only in the scratchpad, never in git.

Chain: build.py plan.json -> work/edl.json + work/overlay.json; pieces.py (cut pieces, cached by key; voice from the cleaned
wav with 12 ms fades only where pieces do not join); subs.py (Chinese big on top, English small under, name tags);
figs_par.py (stick figures in the top band, 3 processes); compose.py (loudnorm -14, H.264).

Plan segment fields: a, b (talk seconds), speaker, name_tag, place, tag_x (where the name tag sits, put it on the
speaker, not at the frame edge), tag_at, tag_len, subs [{a,b,zh,en}], fig {scene,...}, zooms [{a,b,fx,fy}],
broll [{clip, offset, a, b}] (b-roll clips are pre-cut 1080x1920 files in work/broll/).

Lessons:
- Bad phone mic: noisereduce (stationary, noise from quiet runs) + highpass 90 + lowpass 9000 + arnndn (sh.rnnn) mix 0.6
  + compressor + loudnorm took SNR from about 9 to 16 dB.
- Whisper large-v3 makes up "请不吝点赞..." and other text on unclear audio; a prompt with names leaks into the output.
  Only quote lines several runs agree on; unclear lines go out or become a stick-figure label, never a quote.
- Name tags must sit on the speaker (tag_x). A tag at the frame edge put two wrong names on one student.
- A sub of an off-screen voice ("Amy!") over a solo shot reads as the person on screen saying it: drop it.
- Ask the teacher which person is which in b-roll when the clothes differ from the talk; send a 2-frame preview
  before re-rendering. Tight crops from a 4K landscape clip: 640x1138 up to 1080x1920 is fine with light unsharp.
- No piece shorter than 9 frames (flashes look like glitches): end a zoom exactly where the next b-roll starts.
- Shell: `while pgrep -f "x.py"` inside `sh -c '...x.py...'` matches its own command line and never ends.
