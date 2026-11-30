GARBHA PINDASANA talking-head reel (30 Nov 2026). Build order:
1. cut.py      cut list from the DJI mic speech map (pauses kept short, comic beats longer). m2o.py maps mic time -> output time.
2. aroll.py    talking track: iPhone HLG -> tm_talk.txt tone map (face not hot, not yellow), 1.0/1.06 punch-in anchored at the hair line, mic audio cleaned.
3. classtrack.py  the whole class clip, start to finish, real speed (hable tone map).
4. draw.py     animated black-ink stick figures above his head (pen draw-on, poses on twos, line boil). Scenes keyed to output seconds.
5. caps.py     burned-in captions (EN, or --zh for Chinese), wrap at 800 px so they sit inside the chest box.
6. comp.py     composite: class full screen on FULL runs, chest box (y 1270) on BOXES runs, drawings y 60, captions y 1330. Loudness -14 LUFS.
7. qamat.py    QA sheets + timeline. Two checkers (visual rules, sync/captions) caught: box over chin on a head dip, faces under jokes, captions too wide, box clips 2 frames early, two captions cut mid-word.
