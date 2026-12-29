"""Decode genuine non-interlaced PNG 16-bit RGB grayscale-replicated. Pillow's RGBA mode loses low bytes; no color management, no synthetic upconversion."""
from pathlib import Path
import struct,zlib,numpy as np
def decode_rgb16(p):
 raw=Path(p).read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n';i=8;chunks=[]
 while i<len(raw):
  n=struct.unpack_from('>I',raw,i)[0];kind=raw[i+4:i+8];data=raw[i+8:i+8+n];crc=struct.unpack_from('>I',raw,i+8+n)[0];assert zlib.crc32(kind+data)&0xffffffff==crc;i+=n+12
  if kind==b'IHDR':
   w,h,d,c,comp,flt,inter=struct.unpack('>IIBBBBB',data);assert d==16 and c==2 and comp==0 and flt==0 and inter==0
  elif kind==b'IDAT':chunks.append(data)
  elif kind==b'IEND':break
 bpp=6;stride=w*bpp;raw=zlib.decompress(b''.join(chunks));assert len(raw)==h*(stride+1);rows=[];last=bytearray(stride)
 for y in range(h):
  t=raw[y*(stride+1)];line=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
  if t==1:
   ar=np.frombuffer(line,dtype=np.uint8).reshape(-1,bpp);line=bytearray(np.cumsum(ar,axis=0,dtype=np.uint32).astype(np.uint8).tobytes())
  elif t==2:line=bytearray((np.frombuffer(line,dtype=np.uint8)+np.frombuffer(last,dtype=np.uint8)).tobytes())
  elif t==3:
   for j in range(stride):line[j]=(line[j]+(((line[j-bpp]if j>=bpp else 0)+last[j])//2))&255
  elif t==4:
   for j in range(stride):
    a=line[j-bpp]if j>=bpp else 0;b=last[j];c=last[j-bpp]if j>=bpp else 0;p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);predict=(a if pa<=pb and pa<=pc else (b if pb<=pc else c));line[j]=(line[j]+predict)&255
  else:assert t==0
  rows.append(bytes(line));last=line
 a=np.frombuffer(b''.join(rows),dtype='>u2').reshape(h,w,3)
 # Preserve exact channel data; caller verifies grayscale registration before using any channel.
 return a.astype(np.uint16)
