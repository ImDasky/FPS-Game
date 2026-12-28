"""Produce a viewable PNG of the actual linear metering EXR without drawing a new scene; original EXR remains exact and untouched. Blender CPU file IO only."""
from pathlib import Path
import bpy,sys,struct,zlib,numpy as np
places=sys.argv[sys.argv.index('--')+1:];src,dest=map(Path,places);img=bpy.data.images.load(str(src.resolve()),check_existing=False);w,h=img.size[:];pix=np.asarray(img.pixels[:],dtype=float).reshape(h,w,4)[:,:,:3][::-1]
d=np.rint(np.clip(np.where(pix<=.0031308,12.92*pix,1.055*np.maximum(pix,0)**(1/2.4)-.055),0,1)*255).astype('uint8');line=b''.join(b'\x00'+row.tobytes()for row in d)
def ch(t,b):return struct.pack('!I',len(b))+t+b+struct.pack('!I',zlib.crc32(t+b)&0xffffffff)
dest.write_bytes(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('!2I5B',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(line))+ch(b'IEND',b''));print('actual metering frame',w,h)
