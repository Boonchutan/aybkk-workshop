import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wxcap as W1
W1.FONTS['mono'] = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf'
import wxcap2r3 as X
X.main()
