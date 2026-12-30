"""New original path artwork, reusing unchanged prior font+SVG functions, never execute previous art author or create prior output."""
from pathlib import Path
import ast,sys,hashlib
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
out=Path(sys.argv[1]);prior=Path(sys.argv[2]);assert hashlib.sha1(f'blob {prior.stat().st_size}'.encode()+bytes([0])+prior.read_bytes()).hexdigest()=='de59405b94bd78602e7d3bba292c2490115a1891'
fonts={}
for name,digest in [('DejaVuSansCondensed-Bold.ttf','21f02ebcea75529d3ed9d26e089cd1b9c59a4b784119ba3a96e9bc83cf755ec7'),('DejaVuSans.ttf','57f73e11f51999432bf7ab22ce55b6f945d5eca1bf824404cfa9ec2e3718c84e')]:
 p=Path('/usr/share/fonts/truetype/dejavu')/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==digest;fonts[name]=TTFont(p)
funcs=[n for n in ast.parse(prior.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in ('outline','svg')]
assert len(funcs)==2
exec(compile(ast.Module(body=funcs,type_ignores=[]),str(prior),'exec'),globals())
# Original riverside chalk/paint drawing; flowing open curve segments with stylized moon/river and distinctive hand lettering.
ink='#d3c7ad';accent='#b3b6a4'
rivers=[
 '<g fill="none" stroke-linecap="round" stroke-linejoin="round">',
 f'<path stroke="{ink}" stroke-width="7" d="M25 164 C64 156 79 119 105 119 S148 169 175 169 S215 140 236 143"/>',
 f'<path stroke="{ink}" stroke-width="5" d="M37 196 C76 184 97 159 122 167 S166 204 197 194 S218 179 239 183"/>',
 f'<path stroke="{accent}" stroke-width="4" d="M58 223 C97 211 128 220 160 229 S206 218 233 216"/>',
 f'<path stroke="{ink}" stroke-width="8" d="M127 111 C90 104 77 72 92 42 C75 78 116 92 145 70 C139 91 137 104 127 111 Z"/>',
 f'<path stroke="{ink}" stroke-width="3.5" d="M51 94 L62 88 M162 39 L170 30 M177 90 L190 94"/>',
 '</g>',
 '<g transform="translate(243,30) skewX(-7)">',
 outline('RIVER',0,117,120,272,ink,True),
 outline('REMEMBERS',3,204,55,278,accent,True),
 '<path fill="none" stroke="'+ink+'" stroke-width="5" stroke-linecap="round" d="M12 220 Q124 211 262 228"/>',
 '</g>'
]
gp=out/'L-ORIGINAL_GRAFFITI-002/draft01/native/TEX_URB_RiverRemembers_OriginalMark_002.svg'
gp.write_text(svg(560,280,rivers))
# Original fictional missing-cat tear-off notice; intentionally different from Repair Day event poster.
cat=[
 '<path fill="#d9dbd2" d="M18 16 L491 19 L488 649 L21 656 Z M24 654 L94 654 L88 749 L24 744 Z M104 654 L173 654 L177 737 L103 749 Z M268 654 L337 654 L333 750 L270 747 Z M349 654 L416 654 L423 730 L350 749 Z M430 654 L481 654 L478 740 L432 748 Z"/>',
 '<path fill="#576b70" d="M38 35 H474 V99 H38 Z"/>',
 outline('MEREGATE NEIGHBOURS',52,81,36,401,'#edf1e7',True),
 outline('LOST CAT',40,194,122,435,'#3e4548',True),
 '<rect x="40" y="214" width="432" height="243" fill="#b3bdbb" stroke="#6f8082" stroke-width="3"/>',
 # Original illustrative cat silhouette, not a stolen photograph/brand.
 '<g fill="#58656b"><path d="M116 424 C116 371 157 338 202 337 C185 305 187 274 207 250 L234 281 L280 278 L308 248 C330 290 329 320 311 342 C360 350 398 382 402 424 Z"/><path fill="none" stroke="#58656b" stroke-width="22" stroke-linecap="round" d="M384 407 C449 379 438 331 408 329"/></g>',
 '<path fill="#e2e1d5" d="M206 298 L228 305 L211 312 Z M285 304 L306 297 L304 311 Z M244 334 L263 334 L255 345 Z"/><path fill="#d4d6cf" d="M183 405 Q222 391 238 420 L177 422 Z M281 419 Q295 393 330 405 L337 421 Z"/>',
 outline('MISO',41,524,88,420,'#3e4548',True),
 outline('Grey coat. White paws.',43,565,43,425,'#4e5555'),
 outline('Seen near the courtyard.',43,604,34,425,'#4e5555'),
 outline('Leave a note at the corner shop.',43,639,30,425,'#4e5555'),
 '<path d="M22 651 H488" stroke="#8f9a98" stroke-width="1.5" stroke-dasharray="5 4" fill="none"/>'
]
for x in [40,120,282,364,440]:
 cat.append(f'<g transform="translate({x} 738) rotate(-90)">'+outline('MISO',0,0,25,72,'#576b70',True)+'</g>')
pp=out/'L-ORIGINAL_POSTER-002/draft01/native/TEX_URB_LostMiso_OriginalNotice_002.svg';pp.write_text(svg(512,768,cat))
for p in [gp,pp]:print(p.name,len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest())
