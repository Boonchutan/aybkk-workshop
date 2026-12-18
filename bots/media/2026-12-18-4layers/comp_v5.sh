#!/bin/bash
# Chinese with the English v5 layout (captions 60 px under the chin at CAPY 1116, box at BOXY 1225): comp.py in ZH mode, caps track swapped
# to zh/caps_zh_v5.mov without editing comp.py. Output work/4 layers ZH v5.mp4.
# AROLL: the English v5 that was delivered (work/4 layers v5b.mp4) uses the zoom-fixed face track from aroll_zoomfix.py (the last frame
# no longer snaps back to 100%), so the Chinese v5 does too.
cd /tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/layers
ZH=1 BOXY=1225 CAPY=1116 MIXVOL=1.1 AROLL="$PWD/work/aroll_video_v5.mp4" python3 -I -c "
import sys; S = sys.argv[1]; sys.argv = ['comp.py', 'work/4 layers ZH v5.mp4']; sys.path.insert(0, S + 'scripts')
import comp; comp.SRC['caps.mov'] = comp.B + 'zh/caps_zh_v5.mov'; print(comp.SRC, comp.BY, comp.CAPY); comp.main()" "$PWD/"
