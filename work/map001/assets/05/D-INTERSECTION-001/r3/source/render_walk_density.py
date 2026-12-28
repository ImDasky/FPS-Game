"""Capture the same actual inner walk at identical scale before and after restoring native PBR texel density. Does not change textures or render an invented environment."""
from pathlib import Path
import sys
k=sys.argv.index('--reference-program');s=Path(sys.argv[k+1]);del sys.argv[k:k+2];text=s.read_text();marker="for v in k.views.split(','):";assert text.count(marker)==1
text=text.replace(marker,"views.update({'inside-paving':((9.44,2.64,.49),(9.79,1.93,.10),53,760,495),'paving-eye':((8.09,4.15,1.62),(9.80,2.18,.10),43,760,495)})\n"+marker);exec(compile(text,str(s),'exec'),{'__file__':str(s),'__name__':'__main__'})
