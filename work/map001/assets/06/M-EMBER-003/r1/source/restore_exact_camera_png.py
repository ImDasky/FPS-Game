"""Restore the *exact original encoded* active camera PNG using its verified donor and compact delta.
Usage: python restore_exact_camera_png.py ORIGINAL_CLEAR.png DELTA.json OUTPUT.png
Refuses to replace an existing output. Python standard library only.
"""
import base64,hashlib,json,struct,sys,zlib
from pathlib import Path
h=lambda b:hashlib.sha256(b).hexdigest()
def chunks(body):
 assert body[:8]==b'\x89PNG\r\n\x1a\n';out=[];i=8
 while i<len(body):
  length=struct.unpack_from('>I',body,i)[0];typ=body[i+4:i+8];dat=body[i+8:i+8+length];crc=struct.unpack_from('>I',body,i+8+length)[0];assert zlib.crc32(typ+dat)==crc;out.append((typ,dat));i+=length+12
 assert i==len(body) and out[-1][0]==b'IEND';return out
def wrap_chunks(lis):return b'\x89PNG\r\n\x1a\n'+b''.join(struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))for t,d in lis)
def original_bytes_from_patch(base,rec):
 assert h(base)==rec['base_sha256'];src=chunks(base);non=[(t,b)for t,b in src if t!=b'IDAT'];raw=bytearray(zlib.decompress(b''.join(b for t,b in src if t==b'IDAT')))
 for i,b in rec['actual_changed_scanline_runs']:raw[i:i+len(base64.b64decode(b))]=base64.b64decode(b)
 out=zlib.compress(raw,1);pos=0;chunks_out=[];kk=0
 for x in rec['target_chunk_recipe']:
  if isinstance(x,int):chunks_out.append((b'IDAT',out[pos:pos+x]));pos+=x
  else:assert non[kk][0].decode()==x;chunks_out.append(non[kk]);kk+=1
 assert pos==len(out)and kk==len(non);result=wrap_chunks(chunks_out);assert h(result)==rec['exact_target_file_sha256'];return result

if __name__=='__main__':
 base,patch,dest=map(Path,sys.argv[1:]);data=original_bytes_from_patch(base.read_bytes(),json.loads(patch.read_text()))
 with dest.open('xb')as f:f.write(data)
 print(len(data),h(data))
