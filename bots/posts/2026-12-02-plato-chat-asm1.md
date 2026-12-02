# Plato chat: IDCN#3 Assignment #1 video edit (2 Dec 2026)

- Job: edit Boonchu's talking-head "Sanskrit number 1-30" (Drive folder 09_IDCN#3 material).
- PRIVATE: for the IDCN#3 group only. Never post. The video is NOT in this public repo; it lives in the chat scratchpad and goes to Boonchu by file.
- Drive files over 10 MB cannot come through the Drive connector. Boonchu shared the folder by link for the download; asked him to set it back to Restricted.
- Source: 3840x2160, 24 fps, 94 s. Used the camera sound (cleaner than the separate WAV: about 30 dB vs 22 dB speech-to-noise). WAV starts 8.007 s before the video, no drift.
- Timing: he says each number, then leaves about 1.5 s for the student. 30 loud bursts from 11.8 s to 87.9 s.
- Layout (1920x1080 output): title top-left (big in the intro, small after), number card right (numeral, romanized, Devanagari, English + 中文), short big-head stick student bottom-left who cups an ear while he says it and repeats it in a bubble, EN + ZH subtitles for the spoken lines, bottom strip "AYBKK - ashtanga shala bangkok" + EN/ZH disclaimer.
- During the count the number card is the subtitle (no double text at the bottom).
- Tools: scratchpad asm1/render.py + stick.py (Pillow, raqm shaping for Devanagari), fonts from npm @fontsource (Noto Sans Devanagari, Nunito, Noto Sans SC chinese-simplified).

## Delivered (2 Dec, about 21:55 Bangkok)
- File sent to Boonchu in chat: ASM1-Sanskrit-1-30-IDCN3.mp4 (1920x1080, 94 s, 25 MB). Not in the repo, not posted.
- QC: 3-lens review workflow (layout, sync, brief) passed all 8 brief items; Sanskrit/Chinese fact-check passed (sanskritdocuments.org, learnsanskrit.org).
- v2/v3 fixes from QC: subtitle 1 moved to 2.6 s (his first word is at 2.7), steady card panel with crossfade, title fade out then in, bigger EN/ZH disclaimer + disclaimer in the opening title, English and Chinese on their own card rows, fade to black at the end, steady +10.6 dB gain with a limiter (loudnorm pumped the room hiss).
- Waiting: his check of the video.
