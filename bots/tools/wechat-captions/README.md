# WeChat Channels (视频号) Chinese-caption versions of Reels

Job from Boonchu, 21 Nov 2026: take his clean (no-caption) Reel exports and burn in simplified-Chinese captions with exactly the timing and look of his English Instagram versions.

## How it works
1. `diffmap.py ref.mp4 clean.mp4 out_prefix`: compares the English reference with the clean file. What is left is the burned-in captions. It saves a rows-by-frames map, so every caption line shows as a bar: where it sits and the exact frame it turns on and off.
2. Write a spec (`specs/chN.json`): one event per caption line, with `f0` (first frame), `f1` (first frame without it), `cy` (centre height, 0 to 1), `size` (font size as a share of the width), `fill` (white, cream, yellow), optional `anim: "ring"` and `audio: {gain_db}`.
3. `wxcap.py spec.json --still 250,470 out.png` previews frames. `wxcap.py spec.json` encodes: source size and frame rate, x264 CRF 14 slow, colour tags kept, audio copied (or gain plus limiter when `audio` is set).
4. `qa_timing.py clean.mp4 out.mp4 spec.json` proves each caption turns on at its planned frame.

## Fonts (Google Fonts, not stored here)
- Body: Chiron GoRound TC Black (bold rounded, covers simplified characters).
- Trailing ，。、；： are drawn with Noto Sans SC Black, because the TC font centres them the Taiwan way.
- CTA: ZCOOL QingKe HuangYou (condensed display). Emoji: Noto Color Emoji.

## Rules learned
- Chinese burned-in captions: no comma or full stop at the end of a line. Keep only ？ and ！.
- 上床 alone reads as a sex joke. Use 睡觉.
- The Chinese font size is about 1.13 times the English one, so it carries the same weight on a phone.
- Copy his little animations (the "Mula bandha is calling" phone-ring shake is the `ring` table in wxcap.py).
- Check the loudness of the clean file against the version he posted. channel4's clean export was 9 dB quieter, so it got +9 dB and a limiter.
- The Drive connector refuses uploads over 10 MB. Full-quality videos go to Boonchu in chat.

## Part 2 (same day): the five harder reels
- `refscan.py ref clean outdir` aligns the English reference with the clean file frame by frame (works for 24 fps reference against a 30 fps clean file, and for HDR clean against SDR reference), finds every caption change and makes contact sheets. `stepfind.py` shows any time window frame by frame, for word-by-word captions.
- A workflow then ran one reader per reel (exact on-screen text and frames), a translator (timed Chinese steps) and a reviewer. Result: `out/five_result.json` (not stored: large). `mkspec.py` turns it into `specs/chN.json`.
- `wxcap2.py` draws blocks whose text is laid out once for the full line and revealed step by step, so nothing moves while a line builds. It supports a serif look (Noto Serif SC Black), hard drop shadows, left-aligned stacks with one shared left edge per sentence, and HDR: HLG sources are encoded as HEVC Main10 HLG with the text at HDR reference white.
- For a 24 fps reference, lock caption times to seconds, not to the picture: clean frame = ceil(1.25 x reference frame).
- channel7 "had no music": in fact the posted version was the room sound 19.3 dB louder plus a music bed at 120.0 BPM in F minor. `bed120.py` synthesises an original bed with that tempo, key and tone balance; it is mixed 2 dB under the boosted room sound.
- Watch the disk: helper agents left 2 GB of frames in out/agents and an encode died with "no space left". Clear old scratch folders before encoding.

## Part 3 (22 Nov): what the independent check caught, and the Drive limit
- Run an independent checker on every finished file before sending. It caught four things my own checks missed:
  1. The "ring" shake tilted the opposite way to the English (Pillow rotates counter-clockwise for a positive angle).
  2. Full-width ！ and ？ in the rounded TC font sit in the middle of their cell and leave a gap. Fix: draw the font's own Latin `! ? , : ;` in their place (`SUB` in wxcap.py).
  3. A comma on line 1 of a two-line block hung into line 2. Fix: the Latin comma plus line_gap 1.20 to 1.28.
  4. In ZCOOL QingKe HuangYou, 入 looks like 几. The CTA lines now use the rounded body font.
- Fix every reel that shares a flaw, not only the ones the checker reached.
- Drive connector: uploads over about 3.1 MB per call are refused (4.2 MB request cap), even though the first error message says 10 MB. No video of this job fits. Full-quality files go to Boonchu in chat with SendUserFile. Small docs (the caption check list) upload fine.
- The plan's weekly limit can stop a workflow part-way. Re-run only the checkers that did not finish (pass the channel list as `args`).

## Part 4 (22 Nov): final set and what the last checks changed
- All 7 files passed an independent check (text equals plan, timing within one frame of the English, no drawing defects).
- HDR masters: Boonchu's own burned-in white graphics sit at 10-bit code about 1020, far above HDR reference white. Captions drawn at reference white (75%) look dull beside his title chip. `wxcap2.py` now converts the overlay full-range with `HDR_LIN = 1.0`, so caption white lands on the same level as the chip.
- channel2 (serif, shadow only): white words go faint on pale floor, as in the English. A hairline edge (stroke 0.024) keeps the thinner Chinese strokes readable.
- Lines ending in a full-width ？ or ！ are centred on their ink.
- Known, accepted differences from the English (told to Boonchu): English words fade or pop in over about 4 frames, Chinese words cut in on the middle frame of that fade; Sanskrit counts use the count-sheet spelling (Sapta, Astau, Dasa, Ekadasa).
- Final files delivered in chat: channels 4 and 6 (22 Nov morning), 5 and 7 (22 Nov), 1, 2 and 8 (22 Nov, last set). Posting plan from Alex: channel4 Mon 23 Nov, channel6 Tue 24 Nov.

## Part 5 (23 Nov): Urdhva Kukkutasana version B for WeChat (made from our own edit, not from a posted Reel)
- build.py (bots/tools/class-reel) now takes `zh_blocks` (Chinese whole-line blocks on the English phrase timing, ids may merge), `zh_style` (size 0.0655 = 1.13 x English, line_gap 1.22), `chip_map` and `workdir`.
- Translation ran as 2 translators + 1 strict reviewer. Lessons: 大师 often reads ironic in mainland China (fake gurus), use 高手; 功夫 reads as kung fu; 推地 is the cue for 'push the floor away'; 后背拱起来 for 'back round'; 来AYBKK练习吧 with no spaces; line-end …… dropped too.
- Asana names stay in Sanskrit (house style); 上公鸡式 for Urdhva Kukkutasana is unconfirmed. 手倒立变体 = handstand variation.
- FACT: Urdhva Kukkutasana A/B/C is in Advanced A (third series), not Intermediate. Never write 二级 or 中级序列 about it.

## Part 6 (6 Dec): "More energy" reel, same method, all in one session
- Fonts are not in git: fetch the variable fonts from github.com/google/fonts (ofl/chirongoroundtc, notosanssc, notoserifsc, zcoolqingkehuangyou) and make the 900/800 instances with fontTools.varLib.instancer into ../fonts.
- Edits-app captions: words fade in, left-aligned text, each caption box centred by its widest line, and a one-line caption sits at the SAME centre height as a two-line one (cy 0.752 for all). A caption that ends a sentence keeps the left edge of the one before (use `groups`).
- `qa_blocks.py clean out spec` checks a wxcap2 block spec frame by frame (title always on, no caption in the gaps, every step changes on its frame).
- The independent check found two flashes (a word shown for 1-2 frames before the block cleared). When the English flashes a word, move that word into the next block instead.
- crf 20 gives about 96 MB for 55 s at 1440x2560 (crf 14 was 215 MB). Send the crf 20 file in chat.

## Part 7 (8 Dec): "Backbend teacher" reel, 4K HDR, title on a white box
- wxcap2.py has a `box` option (block key): `{"fill":[255,255,255,185],"padx":0.35,"pady":0.2,"radius":0.32,"per_line":true,"desc_part":0.3}` draws a rounded box behind the text; per_line gives Instagram-style boxes, one per line (an emoji line gets its own small tab). Boonchu wants the white box a bit see-through (alpha 185).
- Captions in this reel were centred vertically (a one-line caption sits half a line lower than line 1 of a two-line caption). "More energy" was the same. Measure one-line against two-line before choosing.
- 4K HDR stills: PIL warns about a 'decompression bomb' on the multi-frame strip; harmless.
- Independent check caught: B17 and B18 are one run-on sentence with the same English left edge, but en_boxes.json measured B17 on its one-frame leftover word, so the shared edge was missed and the Chinese jumped 6% sideways at 54.9 s. Fix: group ["B17","B18"]. Lesson: measure each block's left edge on a frame where its full text shows, never on a leftover frame, and group every run-on pair whose English edges match.
- The native check flagged B07 这个会过去的，很快的 as literal; the refuter showed it is natural spoken Chinese (like 别怕，不疼的，很快的). Kept.
- qa_blocks.py now takes the caption band as two extra args (fractions of height): `qa_blocks.py clean out spec 0.44 0.57` for captions in the middle; no args = the old bottom band 0.70-0.83.

## Part 8 (8 Dec): "Uttitha" reel (Utthita Hasta Padangusthasana), made by a spawned agent, then checked
- 14 captions, each appears whole, back to back, centred near the top at its own English height, no title. English ref 1440x2560 at 24 fps, clean 2160x3840 at 30 fps: clean frame = ceil(1.25 x ref frame).
- Tools in uttitha/ (copied from the agent's scratch): wxcap2r3.py = wxcap2.py plus a spec option `"hdr_range": "limited"` that puts caption white at 10-bit 940 like Instagram's (default wxcap2 white is 1020). qa_r3.py = block QA for a top band and no title. mkspec_uttitha.py (run with `0.0465 0.041`: Chinese size, Latin asana-name size; it imports inkcal from the scratch tools folder, so fix that path before reuse).
- Native check changes: c01 line break at the natural pause (这个体式 / 你只想赶紧熬过去); c04 ends on ⋯⋯ (U+22EF twice). U+2026 … sits on the baseline in Chiron GoRound and looks Western; ⋯ sits mid-height, the mainland way.
- Boonchu (8 Dec, "ok"): asana name stays Latin only, c04 keeps 过关, c14 keeps 找平衡吧.

## Part 9 (9 Dec): "Dwipada" (leg-behind-head) reel, English edit has speed ramps
- Boonchu: "The video has speed ramp part that is not match. Just do the original with Chinese without cutting the video." So the master is the full clean file (36.1 s) and the English (34.4 s) only gives the captions and where they land.
- dwipada/align.py ref clean map.json: matches every English frame to a clean frame by picture (90x160 grey, caption rows masked, a DTW path where the clean index moves 1-6 frames per English frame). Prints the speed per half second, so the ramps show (here 1.4x at 2.5-5.8 s, up to 2x at 7-9 s, 1.2x at 12.7-15 s). Mean cost 0.026; a cost bump at the end was only motion.
- dwipada/warp.py: makes a 540x960 copy of the clean file re-timed to the English, so the normal refscan.py and stepfind.py work on it (refscan then maps 1:1). Readers report ENGLISH frames; mkspec maps each change to clean frame map[k] (content-locked: never before the English picture). Captions get longer where the English was sped up.
- Style here: the title is the Instagram "strong" look (white, thin black outline, heavy hard shadow down-right): stroke 0.04, shadow {dx 0.055, dy 0.085, blur 0, alpha 1}. Captions are bottom-anchored (a one-line caption sits on line 2 of a two-line one), two English sizes (B03-B06 about 12% smaller: Chinese 0.041 against 0.0465), and B11 sits at x 0.541 like the English.
- SDR full-range source (yuvj420p): wxcap2 keeps the range; H.264 crf 14 came out 295 MB for 36 s of 4K.
- qa_blocks.py with the band 0.455 0.53 passed.
- Independent checks: the visual check found nothing. The native check (B09 confirmed by a refuter) changed 髋就会被迫卷起来 to 骨盆就会被迫后倾: when Boonchu's English says "the hip curls" he means the pelvis tucking under. Lesson: translate "hip" by what moves (髋关节 for rotation, 骨盆 for tilt or tuck), never word for word. B12 ends on 髋关节, not a bare 髋.

## Part 10 (12 Dec): "Drishti" reel (posted Reel Dg1CGZFhmPM, clean file "Drishti.mp4" in Drive, Social media post)
- English: 1440x2560 24 fps, 65.9 s. Clean: 1440x2560 30 fps HEVC full range, 1974 frames, same timing (clean = ceil(1.25 x ref)).
  Title "You know it... but always forget." in a white box the whole video; 11 captions appear whole, centred near the top;
  "Aybkk.net" (mono font) from English frame 1479 to the end is only in the posted version, so it is drawn too (JetBrains Mono Regular, run_wx.py adds FONTS['mono']).
- Caption frames were read by eye from bandmulti.py strips (refscan's segments follow picture cuts here, not text). inkbox.py gives each line's ink box.
- Chinese sizes from the English (about 1.13 x): title 0.045 on a see-through white box, C01 0.038 (3 lines), most 0.0465, C07 0.043, C09 0.050, C11 0.040, ⋯⋯drishti 0.068 with 凝视点 0.046 under it.
- Translation: 2 translators + strict reviewer. Title 道理都懂⋯⋯一上垫就忘. C08 shows the Sanskrit word big and the Chinese term 凝视点 under it.
- Audio: the posted English has a music track (beat in the posted audio, not in the clean file). The clean file is room sound only, 16 dB quieter. Master = room sound +12 dB with limiter (-21 LUFS); music not copied (licence). Boonchu can add music in WeChat.
- qa_blocks.py raw/clean.mp4 master spec 0.19 0.32: PASS.
- Independent check (visual + native + verifier): native "ready", no text change. Visual: C01 was too small next to C02 (0.98x the English, then a 22% jump at the cut) -> 0.043 with line_gap 1.2. Two 1-frame nudges so the text changes on the shot cut like the English: C09/C10 at clean 1373, URL from 1848 (ceil(1.25k) lands one frame after a cut). qa_blocks PASS again. Sent to Boonchu 12 Dec.

## Part 11 (12 Dec): "Scorpion" reel (posted Reel Dg1GrXvhIlZ, clean "Scorpion.mp4" in Drive, Social media post)
- English 1440x2560 30 fps SDR; clean 1440x2560 30 fps HLG HDR 10-bit; same 1307 frames, so frames map 1:1.
- Change frames found with a white-text mask IoU between frames (min RGB > 232 in the band), then read by eye with bandmulti2.py strips (labels now use 30 fps).
- Title "5 things you need to get this." in a white box until frame 1227, then it goes away and "aybkk.net" (white bold, same caption font) comes in low (cy 0.803) to the end. Chinese does the same.
- 10 captions (C01 bigger: 0.056; the rest 0.044, line_gap 1.15), C09 keeps "Most important:" + empty line + item 5.
- Audio: posted = clean +18 dB (corr 0.99, no added music), so the master uses gain 18 dB with limiter 0.89 (-14.3 LUFS).
- HDR: wxcap2r3 with hdr_range limited (caption white at 10-bit 940), HEVC Main10 HLG crf 18, 60 MB.
- qa_blocks.py 0.19 0.33: all caption checks pass; it flags the title missing from 1227, which is on purpose.
- Independent check: visual "ready" (timing exact, white at 940, -14.3 LUFS). Native, verified: C05 悬停在团身倒立 -> 停在团身手倒立 (悬停 is a drone word and needs a place; 手 makes it a handstand, not a headstand); C09 引导 -> 辅助 (Chinese Ashtanga students call a hands-on assist 辅助; 引导 leans to verbal guiding). Also taken: C03 具备几样东西 -> 这几样东西, C09 cy 0.259, URL size 0.042 (English width). Sent 12 Dec.
- Lesson for later Chinese captions: "guide/assist" in Mysore = 辅助; "hold a tuck handstand" = 停在团身手倒立.

## Part 12 (12 Dec): "Tittibhasana" reel (posted Reel Dg1JBQQBYXC, clean "titibhasana.MP4" in Drive, Social media post)
- Made quickly by a forked agent. English 1440x2560 30 fps SDR; clean HLG HDR 30 fps; both 1434 frames (1:1).
- yt-dlp hit Instagram's anonymous rate limit on /reel/; the /p/<id>/ URL worked.
- One caption for the whole video, Instagram "strong" style (white, thin black stroke 0.04, hard shadow dx 0.055 dy 0.085): 我们走回家的样子 / 像阿斯汤加部落 (size 0.059 = 1.13 x the English em 0.052, cy 0.151, line_gap 1.15).
- "Aybkk.net" (35.07-38.07 s) is already burned into the clean file: do not redraw it (a redraw showed as a double). Always check the clean file for end text before adding a block.
- Audio: post = clean +9 dB (corr 0.95, no music). gain 9, limiter 0.89: -16.3 LUFS vs post -15.3.
- qa_blocks.py band 0.11 0.20: PASS. Master 68 MB HEVC Main10 HLG.

## Part 13 (12 Dec): "Bull breath" Kapotasana reel (posted Reel Dg2XTYPBGYC, clean "Bull breath.mp4" in Drive, Social media post)
- Clean: 2160x3840 HEVC 8-bit FULL range (yuvj420p) bt709, 30 fps, 1912 frames, 63.73 s. Post: 1440x2560 VP9 24 fps. Same timeline in seconds.
- Big Drive files: the connector refuses over 10 MB, but a file shared by link downloads with curl from drive.usercontent.google.com/download?id=<id>&export=download&confirm=t (test with -r 0-1023 first).
- The clean file has the English voiceover (the post adds music, corr 0.23). The clean ALSO already has the bull sticker (48.4-50.6) and the red devil sticker (56.5-61): never redraw stickers; check the clean file's own frames across the whole length first (lesson repeated from Part 12).
- Boonchu asked for a "children horror font": tools in bull/. horror.py = ZCOOL KuaiLe (OFL, google/fonts raw), slime gradient fill, dark plum outline, drips that grow from the lowest stroke edges after the pop-in, small per-character wobble; no drips from ellipsis dots; '⋯' is not in KuaiLe, use '…'. Styles: slime (narrator), blood (red, the devil's own lines), bone (title, white). stickers.py has our own bull and devil drawings (not used here because the clean already had stickers).
- Layout 1440x2560: title cy 0.115 size 84 (2 lines), captions cy 0.74 size 135 (max 7 chars, one line), HUFF 呼哧！ size 200 shaking at 21.35-22.8 (3 snorts).
- Words: 2 translators, strict reviewer, adversarial checker (no change). Kapotasana = 卡波 (Chinese Ashtanga rooms say 做卡波; 鸽子式 can mean the one-leg pigeon). Devil = 魔鬼 (folk-tale word), pronoun 它; bull = 大公牛 then 公牛. Timing: Whisper large puts a word after a pause too early; reviewers fixed starts with speech-band energy.
- Master: master_bull.py (overlay in 3 chunks, RGB composite, scale full->limited bt709, H.264 crf 17, voice two-pass loudnorm -16 LUFS, no music copied).

## Part 14 (14 Dec): "Navasana lift" reel (posted Reel Dg7Uo3EBLAx, clean "Navasana lift.MP4" in Drive)
- yt-dlp: /p/<id>/ and /reel/<id>/ hit the anonymous rate limit; /reels/<id>/ or /tv/<id>/ worked on the next try.
- English 1440x2560 24 fps SDR, 1405 frames (58.54 s). Clean 2160x3840 30 fps HLG HDR 10-bit, 1740 frames (58.0 s). The English picture runs about 1% slower (offset grows to -0.57 s), so refscan's fixed ratio failed (index past the end). Used dwipada/align.py with the caption rows masked at 0.36-0.62 (captions and sticker sit mid-frame) and warp.py; every block maps by map[k] (content-locked). A cross-dissolve at English 843-858 shows as high align cost only.
- 11 captions + heading "3 key ideas:" (H01), all pop on and off on one frame, centred mid-frame (cy 0.488-0.501). Chinese size = 1.13 x (English cap height / 0.72): normal 0.039-0.040, C01/C03 0.0447, C10 0.0512, H01 0.0665; line_gap 1.2; Chiron GoRound TC Black, soft shadow, no stroke.
- The NOTED notepad + pencil sticker is Instagram's and is NOT in the clean file. We draw our own (navasana/stickers_nav.py): 划重点 in Noto Sans SC Black with a dark outline over a yellow pad (blue band, 7 ruled lines, 5 rings) and a pencil (cyan eraser, dark ferrule, peach tip). Big 372-454, 0.72 size 455-1002 (English frames); the pencil rocks between 36 and 45 degrees every 12 English frames, pivoting on its TIP at the pad edge (the checker caught an eraser-end pivot that lifted the tip off the pad).
- navasana/wxcap2nav.py = wxcap2r3.py plus a sticker layer: spec 'stickers' [{f0, f1, img}] + 'stickers_dir' (PNG files and pos.json with each image's top-left on the clean frame).
- Audio: post = clean +1.8 dB, no music (window correlation 0.5-0.9 with the drift). Master gain 2 dB, limit 0.89: -14.6 LUFS (post -14.4).
- Words (2 translators, judge, native check; independent native check "ready", no change): 有的同学 (not 学生), 一序列口令课, Yoga Chikitsa kept in Latin after 一序列, 一吸一呼 (his order), 把力量聚起来, 肋骨, 班达 + 接管骨盆和双腿 ('hips' = pelvis in a lift-up), 爆发出来的力量 (not 爆发力), 把脊柱拉长, 而是 joins C08 to C09, 来练习，学会怎么做.
- qa_blocks.py band 0.455 0.535: pass (its "TITLE MISSING" is expected: no title). Caption white at 10-bit 940 like the other HDR masters; if it glares on an HDR iPhone, re-render at HLG 75%.

## Part 15 (14 Dec): "Lion chicken" reel (posted Reel Dg7sXoYyATz, clean "lion chicken.MP4" in Drive)
- Boonchu talks to camera, then Led class footage; 38 short phrase captions (1-5 words, some with emoji) low in the frame (cy 0.779) follow his VOICE, plus a title line at the top for the whole video that is only in the posted version (we draw it).
- English 1440x2560 24 fps, 1388 frames; clean 2160x3840 H.264 SDR full range (yuvj420p) 30 fps, 1736 frames. The English PICTURE was retimed (up to -0.33 s) but its SOUND matches the clean sound (lag about 0). Captions that follow speech map by time (clean = ceil(1.25 x English frame)), not by picture. Check the audio lag before choosing picture map or time map.
- Post = clean sound +9.6 dB everywhere (gaps too), no music: gain 9.5 dB, limit 0.89 = -14.4 LUFS (post -14.3).
- The clean file ends with 13 black frames that the English does not show (a black flash at the WeChat loop). Fix: raw/clean_hold.mp4 = trim to 1723 frames + tpad clone 13 frames (crf 8, full range kept, audio copied), used as the source.
- Words (2 translators, judge, native check; independent native check "ready"): title 明白这一点，你的小我就没了 (小我 = ego); 我觉得这是/我读过最醍醐灌顶的/一句话; 🦁 迎上去, 绝对安全, 鸭子 🦆, 公鸡 🐓 (Apple's emoji is a rooster), 你最好快跑” (we close the quote the English left open), 虫子说的 🐛; 每个同学; 循序渐进/持之以恒/从不急于求成; 一个同学的狮子 / 是另一个同学的公鸡 (reads like 一个人的蜜糖，是另一个人的砒霜); 视角.
- Independent check moved 3 cards to the voice: 迎上去 starts when he says "go towards it" (English card was 0.6 s late and only 0.5 s long), 虫子说的 stays until "worm" ends, 因为 starts 0.3 s earlier; 我们看世界 starts on the cut. wxcap2nav.py now takes 'emoji_scale' (1.25 here: Noto emoji at 1.02 looked smaller than Apple's in the English).
- qa_blocks.py band 0.755 0.805 passes; its "text changes with no visible change" at 1253 is a false flag (two 5-character lines of the same width; frames checked by eye).

## Part 16 (15 Dec): "What backbend" reel (posted Reel Dg9k1lDBqM8, clean " What backbend.mp4" in Drive, note the leading space)
- Easiest kind: clean = 1440x2560 HEVC SDR full range, 24 fps, 1212 frames, the SAME frames as the English (offset 0), so caption frames copy 1:1. Voice-over reads the captions; post sound = clean -2.1 dB (corr 1.00), master gain -2.1 = -14.0 LUFS like the post.
- 34 phrase captions in 9 questions, one centred line near the top (cy 0.204), Instagram text style: white bold rounded, thin black outline (~4 px), no shadow, no title. Chinese size 0.0643 (= 1.13 x cap 0.041 / 0.72), stroke 0.045, shadow None.
- Words (2 translators, judge, native check; independent native check ready): 还是你会试着 for the refrain "Or do you try to"; 胸腔 (not 胸口); 大腿前侧; 下后弯 for drop back (not 下腰: it suggests bending from the lower back); 收住下腹 / 来连接班达 (no 你的); 倒立 TikTok keeps his tic-toc pun; Kapotasana / Ganda Bherundasana in Latin with 比如 (the independent check replaced a stiff trailing 做…时, which also made p30 too wide); 还是全都做 / 还是都不做; 你做的 / 是哪种后弯？
- Latin words in Chiron GoRound run about 15% wider than Instagram's font: check the widest Latin line against the English width.

## Part 17 (17 Dec): "3 things" reel with stick figures (posted Reel DhDWqQNBtGW, clean "3things.mp4" in Drive)
- English 1440x2560 24 fps SDR, 926 frames (38.58 s), music only. Clean 2160x3840 HEVC HLG HDR 10-bit, 30 fps, 1155 frames, no text at all (we draw title, captions and Aybkk.net). The English picture slips up to 0.17 s behind its own music; the clean keeps the edit's sync, so we map captions by PICTURE: three/align3.py (align.py with rows masked at 0-0.15 and 0.44-0.57) -> out/map.json, mean cost 0.035.
- The clean is 24 fps footage made 30 fps by repeating every 5th frame. map.json can land a cut on the second of two equal frames, making a card 1 frame late. mkspec_three.py steps back over a repeated frame (out/dups.json = clean frames whose mean luma change is under 1 at 540x960). This moved c1 to 31 and c7/c8 to 716; all other boundaries were exact.
- Title on a white box (English opaque, ours see-through white 185 by his 8 Dec rule), black text: size 0.0403, box pady 0.39, desc_part 1.05, radius 0.28 = the English 114 px box at 1440. Text colour must be true black: wxcap2three sets W1.COL['black'] = (0,0,0) (16,16,16 lifts to grey in HLG).
- Captions: white Chiron GoRound 900, size 0.0388 (1.13 x cap 0.0247 / 0.72), centred at cx 0.533 like the English, cy 0.500 (two lines) or 0.512 (line-2 position). Hard dark drop shadow: dx -0.035, dy 0.045, blur 0.03, alpha 0.95, colour (0,0,0) (the (8,8,12) default at 0.75 looked grey and soft in HLG).
- Sound: same music, lag 0, post -14.4 LUFS vs clean -14.0: gain -0.4 dB, limit 0.89 = -14.6 LUFS.
- STICK FIGURES (Boonchu: "Add some stick figure animation"): three/figs_three.py draws one PNG per English frame (out/figs4k, FIGW=2160 FIGOUT=out/figs4k; FIGRANGE=t0,t1 redraws one stretch), chibi.py figures, black ink, white halo, gold accents, short Chinese labels that repeat each caption's own word. They go in as stickers (wxcap2three.py = wxcap2nav plus lazy sticker loading and HLG conversion of the drawn box only: 11 min for 4K). One scene per caption, in a corner chosen by checking all four corners over every shot of that caption.
- The independent figure check caught: the c8 figure on a backbender's upside-down face (now TL until the cut at English 25.04 s, then BR) and the c2 figure on the teacher's face (now BL); a white head with eyes floating before its outline at every scene start (fills and labels now wait until the outline is 90% drawn); push-ups unreadable with the big head (curls with upright dumbbells); a fold that became a ball (seated fold, head radius 18, legs longer); the swing drawn as tipping the whole figure (now hands planted, crossed legs pump, gold ticks); hollow day boxes that read as filled (white-filled boxes); AYBKK cutting through the house walls (size 31). Native check: label 呼吸送到后背 must match the caption (not 吸气到后背); 稳住呼吸 not 慢慢呼吸 (Ashtanga breath is steady, not slow); 瑜伽感知 and 荡不起来 are right.
- Second figure check (v2) caught more bodies under figures, all fixed by switching corner ON A CAMERA CUT (figs_three.py at()): c4 TL->'BLH' (40,1240: higher, on the red mat; BL was on the teacher's crown) at clean 298; c7 BR until 656 then TL; c8 TL until 748, 'BRX' (a lower-left BR spot) until 807, BR until 897, then TR, ending at 966; c9 TR from 1017. Where no corner is free for a whole shot (c1 before clean 60, c2 before 150) the scene starts on the next cut instead. Swing redrawn: hands planted, crossed legs sway, gold motion arcs. Lesson: check a corner against EVERY shot of its caption, not one frame per scene; the busy Mysore room has few free corners. Latin-only lines (Aybkk.net) take the English width, not the 1.13 CJK rule (size 0.0359).

## Part 18 (18 Dec): "Durva" reel, Xiaoma in Durvasana (posted Reel DhGBmoTBIWK, clean "xiaoma Durva.MP4" in Drive), first job with WORD FADES
- Drive: "xiaoma Durva.MP4" (id 10OR4hQ-vGzOlYIV58KpEIPpbISHcxX7l, 68.7 MB) came in about 15:09 UTC; an earlier search found only "durvasana.mov" in "4 layers", which is a different raw clip (43.7 s, 24 fps, 1728x3072), not the edit. Search again before using a near-match.
- yt-dlp: /reel/ and /reels/ gave 429; /p/<id>/ worked on the first retry about 3.5 min later (retry loop: one URL form every 200 s, rotating /p/, /tv/, /reel/, /reels/).
- English 1440x2560 VP9 24 fps, 819 frames (34.13 s). Clean 2160x3840 H.264 SDR FULL range (yuvj420p), 30 fps, 1022 frames (34.07 s), ONE continuous handheld shot (no cuts), no burned-in text. Same edit: picture map mean cost 0.0004 (align3 with caption rows 0.18-0.40 masked). The English picture sits about 1.5 clean frames behind the clean's own picture/sound relation (transcode); captions were mapped by PICTURE (content-locked), with Part 17's step-back over repeated clean frames (24 -> 30 pulldown) for the hard block offs.
- Caption style: Edits-style auto captions. Each English WORD fades in over about 5 English frames (0.21 s) with an ease-in curve (alpha ~ t^1.6; outline fades with the fill). A block holds 1-2 lines, LEFT-aligned at a fixed x 0.2925 (not centred by its widest line), vertically centred at y 0.2807 (a one-line block sits half a line lower than line 1 of a two-line one). Blocks cut off hard, often while the last word is still fading in. White, thin black outline (~2.3 px at 1440), no shadow, no box; cap height 0.0284 W.
- Chinese: size 0.0446 (1.13 x 0.0284 / 0.72), stroke 0.038, line_gap 1.15, Chiron GoRound TC 900. Each Chinese chunk (1-7 characters) fades in with the English word it belongs to.
- NEW TOOLS (durva/scripts in the scratchpad):
  - words.py: per English word, its ink curve (positive diff over 25 against the tone-matched clean frame, summed in the word's box) -> fitted fade start s (T 5, P 1.6) and k50 (half-ink frame).
  - wxfade.py = wxcap2three's Block + chunk fades: layer = sum a_i (R_i - R_(i-1)) in premultiplied RGBA, R_i = the block drawn up to chunk i (laid out once, nothing moves); alpha from the English frame position of each clean frame (smoothed picture map 'kmap'). Positions by the FILL ink of the full layout (ink_lx, ink_cy), not the layer box. pre_vf zoom as before. 34 s of 4K renders in about 5 min; crf 18 = 106 MB.
  - qa_fade.py: compares the output with a ZOOMED no-text reference (clean + the same zoom filter, scaled to 1080x1920 first) so only our text differs: outside the caption band 0 changed pixels; no text outside the plan; each chunk's half-ink frame against its English word's half-ink frame (raw picture map) with the SAME ink-sum measure as words.py. Result: all 45 chunks within 0.8 clean frame (27 ms); all 12 block offs on the exact frame.
  - Lessons from building the check: a thresholded lit-pixel count makes fades look about 1 frame early (a pixel passes the threshold at about 30% alpha), so measure both sides with the same ink sum; and take a chunk's baseline only from its own block's frames (a one-line block sits on the rows of the two-line block before it).
- English one-word flash: "depth." shows 3 frames (with a 3-frame gap before it). The Chinese sentence holds through the flash (B5 off on the flash's end) instead of copying it.
- Zoom ("Zoom Chinese too"): one 34 s shot, so the whole video runs the rhythm (100 -> 105% in 2 s, hold 3 s, out 2.2 s; 4.7 cycles; measured smooth, no reversals; it ends at 104.86%, and the WeChat loop's content jump hides the step back to 100%). Centre cx 0.5, cy 0.9: the practitioner's lowest point (standing foot, later her head on the mat) already touches the bottom edge, so anchoring low keeps the bottom still and trims the ceiling. The first try at cy 0.62 cut about 2% more of her head at 25 s.
- ZOOMPUSH BUG (found by the independent picture check): ffmpeg perspective's `in` counts from 1, so zoompush.py's `between(in,a,b-1)` is false on a shot's LAST frame and that frame snaps back to 100% (here frame 1021 went 104.86% -> 100%), and the rhythm runs one frame ahead. Fix used here: `between(in,a+1,b)` and the rhythm on `in-1` (`mod(in-1-a,P)`); the timeline `enable` uses `n` (from 0) and was widened to `between(n,0,1022)`. Measured after the fix: frame 0 = 100.00%, frame 1021 = 104.85% (planned 104.86%), and the finely measured frames (0-3, 60, 216, 1017-1021) sit on the planned curve within 0.05%. zoompush.py itself still has the bug: fix it there (every multi-shot zoom has a snap on each shot's last frame).
- Audio: post = clean +4.0 dB in every band (overall corr only 0.73 from codec phase, lag 0; no added music). Gain 4.0 dB, limit 0.89 -> -14.3 LUFS, true peak -0.8 dBFS (post -14.2 / -0.8).
- Words (one translator + a strict separate native-editor pass, then the independent native check): 辅助 for both "adjustment" and "assist" (house term, Part 11); 辅助不是为了 / 把你摆进 + 体式里 mirrors "put you in the / asana."; 而是为了教你 / 怎么做到 + 靠自己 for "...get there / yourself." (the independent check: 靠自己 is the usual, warmer self-reliance phrase, not 靠你自己); the native pass replaced 尝到更深一层的滋味 with 先感受更深的体式 (尝…滋味 + 深 over a hands-on assist can be read as innuendo; 更深的体式 is plain yoga talk); B7 is 在那一刻，你会明白 / 该停在哪里: the independent check caught that (a) 学会 also governs B8 and B9 and 学会哪个部位要控制 is not grammatical, while 明白 takes every item (明白该停在哪里、怎么呼吸、怎么放松、哪个部位要控制), and (b) 做到哪一步 is also the everyday way to ask how far a couple has gone, right after 更深 over the most hands-on shot. Lesson: read a list sentence that runs over several caption blocks as one sentence (the verb must take every item), and read every line against the picture under it for double meanings. Also 怎么呼吸 / 怎么放松; 哪个部位要控制; 这是一个学习的过程; 时间久了; 体式就成了你自己的 (the English card says "become", he says "becomes"); 来学吧.
- Independent check (2 agents) caught: B7 学会…做到哪一步 (verb must take every list item across blocks; 做到哪一步 reads as a couple question over a hands-on shot) -> 你会明白 / 该停在哪里; last-frame zoom snap -> zoompush.py fixed (in counts from 1).
