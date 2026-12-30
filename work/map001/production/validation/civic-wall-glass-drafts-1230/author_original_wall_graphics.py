"""Original artwork as editable SVG path source; known licensed existing font outlines, no font binary or scans created."""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from pathlib import Path
import sys,hashlib
out=Path(sys.argv[1])
fontdir=Path('/usr/share/fonts/truetype/dejavu')
fonts={}
for name,expected in [('DejaVuSansCondensed-Bold.ttf','21f02ebcea75529d3ed9d26e089cd1b9c59a4b784119ba3a96e9bc83cf755ec7'),('DejaVuSans.ttf','57f73e11f51999432bf7ab22ce55b6f945d5eca1bf824404cfa9ec2e3718c84e')]:
 p=fontdir/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==expected;fonts[name]=TTFont(p)
def outline(text,x,y,height,max_width,fill,bold=False):
 f=fonts['DejaVuSansCondensed-Bold.ttf' if bold else 'DejaVuSans.ttf']
 cmap=f.getBestCmap();gs=f.getGlyphSet();met=f['hmtx'].metrics;units=f['head'].unitsPerEm
 codes=[cmap[ord(c)] for c in text]; advance=sum(met[c][0] for c in codes)
 scale=min(height/units,max_width/advance)
 ans=[f'<g fill="{fill}" transform="translate({x:.4f} {y:.4f}) scale({scale:.8f} {-scale:.8f})">']
 dx=0
 for code in codes:
  pen=SVGPathPen(gs);gs[code].draw(pen);v=pen.getCommands()
  if v:ans.append(f'<path transform="translate({dx} 0)" d="{v}"/>')
  dx+=met[code][0]
 ans.append('</g>')
 return ''.join(ans)
def svg(w,h,parts):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'+'\n'.join(parts)+'\n</svg>\n'
# Original community garden stencil with open stencil breaks. No copied marks/brand.
ink='#597369'
graff=[
 '<g fill="'+ink+'">',
 '<path d="M62 184 C76 121 118 74 185 68 C152 97 142 124 144 150 C171 134 202 130 235 138 C211 164 183 186 150 187 C138 193 130 207 123 228 L111 224 C118 199 130 183 139 176 C113 176 86 168 68 157 Z"/>',
 '<path d="M62 217 L96 193 L104 204 L81 224 L108 240 L100 251 L63 231 Z"/>',
 '<path d="M148 223 L198 223 L197 236 L145 236 Z M211 223 L243 223 L242 236 L210 236 Z"/>',
 '</g>',
 outline('GROW',250,156,126,250,ink,True),
 outline('HERE',250,238,118,238,ink,True),
]
gp=out/'L-ORIGINAL_GRAFFITI-001/draft01/native/TEX_URB_GrowHere_OriginalStencil_001.svg'
gp.parent.mkdir(parents=True,exist_ok=True);gp.write_text(svg(560,280,graff))
# Original fictional pinned neighbourhood poster: off-white paper boundary, asymmetrical cut,
# clear text, custom graphic and restrained ink. All glyphs outlined, renderer font independent.
poster=[
 '<path fill="#dcd4bf" d="M22 19 L483 13 L489 702 L465 742 L28 748 L17 713 Z"/>',
 '<path fill="#d1c6ae" d="M465 742 L454 720 L489 702 Z"/>',
 '<path fill="#334d4d" d="M39 37 H465 V106 H39 Z"/>',
 outline('MEREGATE COMMUNITY',54,83,38,399,'#eae4d0',True),
 '<path stroke="#a16a45" fill="none" stroke-width="6" d="M52 124 H459"/>',
 outline('REPAIR',52,225,128,400,'#394d48',True),
 outline('DAY',52,322,144,383,'#394d48',True),
 '<circle cx="369" cy="278" r="51" fill="#a16a45"/>',
 '<path d="M348 279 L365 295 L395 258" fill="none" stroke="#eae4d0" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>',
 '<path fill="#a16a45" d="M50 354 H458 V421 H50 Z"/>',
 outline('SATURDAY 10-2',67,398,52,374,'#f3ead5',True),
 outline('BRING ONE THING',52,478,53,405,'#334d4d',True),
 outline('Clothes, tools, small fixes.',53,529,33,398,'#524f46'),
 outline('Learn from a neighbour.',53,566,33,398,'#524f46'),
 '<path stroke="#a16a45" fill="none" stroke-width="4" d="M52 594 H459"/>',
 outline('COMMUNITY HALL',52,640,42,404,'#334d4d',True),
 outline('Drop in. No booking needed.',52,679,30,400,'#524f46'),
 '<path fill="#a16a45" d="M51 701 H182 V706 H51 Z M197 701 H282 V706 H197 Z M298 701 H448 V706 H298 Z"/>'
]
pp=out/'L-ORIGINAL_POSTER-001/draft01/native/TEX_URB_RepairDay_OriginalNotice_001.svg'
pp.parent.mkdir(parents=True,exist_ok=True);pp.write_text(svg(512,768,poster))
for p in [gp,pp]:print(p.name,len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest())
