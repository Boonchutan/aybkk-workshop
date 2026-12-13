# Body Ready reel (13 Dec 2026): talking head in the car + practice clips

Run order: build.py (timeline, face and cutaway pieces, boxes, voice) -> caps.py -> figs_par.py work/figs.mov 3 -> compose.py out.mp4.
Chinese: put zh.json in work/, then caps_zh.py -> figs_par.py work/figs_zh.mov 3 --zh -> compose.py out.mp4 --zh.
Clean for Meta Edits: compose.py out.mp4 --clean. Raw clips live on Drive folder "body ready", never in git.

Lessons (all learned the hard way on this reel):
- A box crop must have the box's shape. A 9:16 crop pushed into a 600x600 box squashed everyone flat; build.py now stops on it (shape_ok).
- Wide chest box: 1040x584 at x 20, y 1300 (landscape clips at full width); square box 600x600 at x 240. One 1080x620 RGBA track written frame by frame.
- Never show the same student moment twice (a later cut that continues a box's moment reads as a repeat). Quick UK cuts: a new student each time.
- Face alone at most 3 s; J-cut the hook voice 0.36 s before the cut to his face.
- Loudness: measure, then gain + limiter (voice -13 before the limiter, final limit 0.86) = about -14.5 LUFS. Dynamic loudnorm ducked the start.
- Lips: picture 60 ms later than the WAV sync (LIP in build.py), the phone audio runs late.
- Caption over a box goes up (y 1120); over a cutaway, up only when the low spot sits on the student's head (FORCE_UP).
- CHINESE FONT: bots/tools/timetable-poster/fonts/noto-sans-sc-*.ttf are CUT-DOWN files (only the poster's characters). Using them drew blank captions. Make full 900/800 instances from google/fonts ofl/notosanssc/NotoSansSC[wght].ttf with fontTools instancer; caps_zh.py stops if any character is missing.
- Chinese terms (translators + judge + native check): 体式, 阿斯汤加, 一序列/二序列口令课, 串联, 活动范围, 带学生, 承担更多体重. Still open: 口令课 vs 引导课.
