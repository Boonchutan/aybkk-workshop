MOVE YOUR BODY WITH REPETITION talking-head reel (10 Dec 2026). Same recipe as Garbha (bots/media/2026-11-30-garbha), with Boonchu's new orders:
- Hook: the punchy part of the last line first (talk 46.40-50.20 "with stretching, with bandha, non-stop..."), then line 1 onward (cut.py HOOK, bmap.py H0 / part='hook').
- Stick figures: chibi.py (big head RH 24 units, short limbs, 2 hair strands, white head, dot eyes that blink), draw3.py (one scene per line, smooth every frame, ease-back pop-in, labels pop on the sport name, scaled up K=1.30 into a 1080x330 canvas at y 145 because the ceiling had room).
- Chest box: 1000x600 at (40, 1300), Mysore footage the whole reel (comp3.py BL: per piece source, in-time, crop x/width and crop-top keyframes). Punch-in only 1.0/1.03 so his chin stays above the box.
- Sound: talk audio cleaned (-14 LUFS) + DJI room sound from 124 s (no voices there) as a bed at about -30 LUFS.
- Title: one line, Liberation Sans Bold on the 50% white box, auto-fit to 1000 px (33 px).
- B-roll picks came from a scout workflow (3 scouts + a picker that checked frames). Clean DJI room time is short (about 19 s) because of close faces, bare legs at the lens and a fixed camera; narrower crops help.
Raw media and outputs stay in the chat scratchpad (scratchpad/move), never in this repo.

v2 after the QA round (2 checkers + refuters, all confirmed real):
- Whisper word starts run 0.4-0.6 s early after pauses: trim cuts and time captions from the voice energy, not Whisper (START 4.25 cut 1 s of dead air after the hook; two captions pinned to measured onsets).
- Big heads need their own head position in push-up poses (hc) or they sink below the mat; keep jumps low enough that hair stays inside the canvas.
- Fixed DJI camera = the same 2-3 students in every DJI shot. Use one long run per student, cut DJI-to-DJI only with a clear punch-in (1.3x+), and crop narrower to drop repeat faces.
- Hook payoff: in the full last line the box shows the hook's shot again on the same words (the same source frame at 'with stretching').
- oldmap.py keeps v1-timed drawing scenes and box offsets valid after the cut changed (map through talk time).

v3 (sent 10 Dec, final): re-check round fixed: the word 'gymnastics' was clipped by the v2 cut (keep to talk 41.0); 0.3 s added after 'AYBKK' with the room sound faded out; captions need 0.22 s of quiet before a new caption (a word's last syllable is not an onset); punched-in handstand crop x0 w1200 top 1210 drops the striped-top student (wheel shorts + frown); CTA crop x20 w1250 top 1478 (face under the caption line, hands on the student); circuit loop as an open arc that clears the hair; FLOW starts from the held fold (no one-frame snap); hook figure complete on frame 0; pop overshoot capped.
Clean copy for Edits: comp3.py out.mp4 --clean (no captions, no title) + captions.txt with times.

Chinese version (10 Dec): 2 translators + native reviewer (zh_final.json, captions_zh_text.json). Terms: refrain 反复活动身体; ladder 加上X / 就是Y; 力量训练, 循环训练, HIIT (Latin), 自重训练 (not 徒手训练), 体操, 阿斯汤加瑜伽; bandha = 收束 (班达 is sound-only and unclear). Title 体操、HIIT、自重训练和阿斯汤加的区别. Build: title_zh.py, capszh.py (Noto Sans SC 900, same times as the English captions), draw3.py --zh (labels from zh_final.json), comp3.py out --zh.

v4 LIST version (10 Dec, Boonchu: 'text on screen, list on the left side, arrow down... they will see Ashtanga does a lot' + 'keep it 1-1 square'):
- list.py: ladder list in the left column beside his face (x <= 225 above y 1100), Barlow Condensed 800 (fontsource, woff2 -> ttf) at 44 px so the words are big in a narrow column; down arrows draw in, words pop (ease-back) on the spoken word, the sport lands in a black pill; each list fades when the next line starts, the Ashtanga list stays to the end.
- draw3.py --nolabels: sport names removed from the drawings (the list names them).
- Square box 600x600 at (240, 1300); square crops keep bodies and mats; faces placed below the caption line; square captions wrap at 700 px (may run a little past the box over his shirt) to keep most captions to one row.
- comp3.py out --list.

v4 fixes + Chinese list version (10-11 Dec 2026)
- Independent check of v4 LIST: sync fine. Box crops fixed: b02 IMG_9136 starts 4.35 (no blurred head at the cut);
  b03 IMG_9128 5.00 at x 120, top 820 (both heads above the caption, the hand-on below it); CTA b10 top 1150 (the whole
  assist shows, not just hands). b09 was a stale cached piece (old top 640): delete work/pc/bNN.mp4 whenever BL changes.
  List: Breathing pops at 41.90 (he pauses after "with"). English v4 was already posted before these fixes.
- Chinese list version: list.py --zh reads list_zh.json (native-checked: 反复活动, 负重, 不停歇, 尽全力, 短暂休息,
  自身体重, 空翻跳跃, 呼吸, 拉伸, 收束; pills 运动 力量训练 循环训练 HIIT 自重训练 体操 阿斯汤加|瑜伽, "|" = line break).
  Noto Sans SC 900, never split a Chinese word (the font shrinks), row height 54 so arrows clear the glyphs.
  capszh.py --square writes caps_zh_sq.mov (lines up to 700 px). draw_zh_nl.mov = copy of draw_nl.mov (only AYBKK label left).
  Build: capszh.py --square; list.py work/list_zh.mov --zh; comp3.py "work/Move your body v4 LIST ZH.mp4" --zh --list
