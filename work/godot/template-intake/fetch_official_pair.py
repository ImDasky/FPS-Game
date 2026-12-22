#!/usr/bin/env python3
"""Bounded Godot 4.8 Linux x86_64 pair only; never fetch a pack, redirect, retry or install globally."""
import argparse, hashlib, json, os, shutil, struct, subprocess, tempfile, zlib
from pathlib import Path

ORIGIN = "https://godot-releases.nbg1.your-objectstorage.com/4.8-stable/Godot_v4.8-stable_export_templates.tpz"
ETAG = '"36733beedb35e4191cf1c8cecd2b2e33"'
ARCHIVE_BYTES = 1351038273
DIR_SHA = "1795941c9e2264a26690e65044b111ea4b98e61235ccb8f4e2fe51d515e0c5d7"
CD_START = 1351034595
CAP = 64*1024*1024
CHUNK = 1024*1024
MEMBERS = {
    "linux_debug.x86_64": (706338665, 29828147, 76843784, 0x9612a278),
    "linux_release.x86_64": (818517690, 30271306, 75827976, 0xed7e099e),
}
BASE = ["curl","-q","--silent","--show-error","--fail","--proto","=https",
        "--no-location","--max-redirs","0","--connect-timeout","30","--max-time","115",
        "--suppress-connect-headers","-H","Accept-Encoding: identity","-H","If-Match: "+ETAG]

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def parse_central(path):
    raw = path.read_bytes()
    need(len(raw)==3656 and hashlib.sha256(raw).hexdigest()==DIR_SHA,"Official metadata pin mismatch; stop before network.")
    offsets={}; entries={}; i=0
    while i<len(raw):
        sig,_,__,___,method,____,_____,crc,csize,usize,n,x,c,disk,______,_______,off = struct.unpack_from("<4s6H3I5H2I",raw,i)
        need(sig==b"PK\x01\x02" and disk==0, "Unexpected ZIP central record.")
        name=raw[i+46:i+46+n].decode("ascii")
        need(name not in offsets and 0<=off<CD_START, "Unexpected ZIP entry or offset.")
        offsets[name]=off
        entries[name]=(off,csize,usize,crc,method)
        i+=46+n+x+c
    need(i==len(raw) and len(entries)==36, "Changed ZIP central directory length.")
    end_by_member={}
    for filename,pin in MEMBERS.items():
        name="templates/"+filename
        need(entries[name]==(*pin,8), "Selective member does not match pin.")
        end_by_member[filename]=min(off for off in [*offsets.values(),CD_START] if off>pin[0])
    return end_by_member

def fields(data):
    last=data.decode("iso-8859-1").strip().replace("\r\n","\n").split("\n\n")[-1].splitlines()
    return int(last[0].split()[1]), {k.lower():v.strip() for k,v in (line.split(":",1) for line in last[1:] if ":" in line)}

def request(args):
    # curl >=8.4 counts a refused unknown-length body towards --max-filesize.
    r=subprocess.run([*BASE,*args,ORIGIN],capture_output=True,timeout=120)
    if r.returncode:
        raise RuntimeError(f"Official request stopped (curl {r.returncode}): {r.stderr.decode(errors='replace').strip()}")
    return r.stdout

class Budget:
    def __init__(self,tmp,prior):
        self.tmp=tmp; self.reserved=prior; self.verified=0; self.calls=[]
    def head(self):
        status,h=fields(request(["--head"]))
        need(status==200 and int(h.get("content-length","0"))==ARCHIVE_BYTES and h.get("accept-ranges")=="bytes" and h.get("etag")==ETAG and h.get("content-encoding","identity")=="identity",
             "Official mirror HEAD does not match range identity.")
    def range(self,a,b,tag):
        n=b-a+1
        need(0<=a<=b<CD_START and 0<n and self.reserved+n<=CAP,"Selective request exceeds scope/cumulative budget.")
        self.reserved+=n  # allocate before requesting; never retry if any request fails
        file=self.tmp/tag
        r=request(["--range",f"{a}-{b}","--max-filesize",str(n),"--dump-header","-","--output",str(file)])
        status,h=fields(r)
        need(status==206 and h.get("content-range")==f"bytes {a}-{b}/{ARCHIVE_BYTES}" and
             int(h.get("content-length","0"))==n and h.get("etag")==ETAG and h.get("content-encoding","identity")=="identity" and
             file.stat().st_size==n, "Conditional range response mismatch.")
        self.verified+=n
        self.calls.append({"start":a,"end":b,"status":status,"bytes":n})
        return file

def read_member(budget,name,next_header,dst):
    start,comp,size,expected_crc=MEMBERS[name]
    meta=budget.range(start,start+29,name+".local-header").read_bytes()
    sig,ver,flags,method,_,__,crc,csz,usz,n,x=struct.unpack("<4s5H3I2H",meta)
    pathname=("templates/"+name).encode("ascii")
    need(sig==b"PK\x03\x04" and ver<=45 and flags & ~0x80e==0 and method==8 and n==len(pathname) and x<=512,"Unexpected local ZIP metadata.")
    expected=(expected_crc,comp,size)
    if flags & 8:
        need(all(current in (0,want) for current,want in zip((crc,csz,usz),expected)),"Local ZIP descriptor fields differ from central pins.")
    else:
        need((crc,csz,usz)==expected,"Local ZIP size or CRC differs from central pins.")
    last=start+30+n+x+comp-1
    need(last<next_header,"Member range exceeds its own bound.")
    data=budget.range(start+30,last,name+".deflated")
    dec=zlib.decompressobj(-15)
    s=hashlib.sha256()
    count=0
    run_crc=0
    with data.open("rb") as f, dst.open("xb") as output:
        need(f.read(n)==pathname and len(f.read(x))==x, "Local member name or header missing.")
        remaining=comp
        while remaining:
            chunk=f.read(min(CHUNK,remaining))
            need(bool(chunk),"Truncated compressed block.")
            remaining-=len(chunk)
            while chunk:
                out=dec.decompress(chunk,min(CHUNK,size-count+1))
                chunk=dec.unconsumed_tail
                need(not dec.unused_data and count+len(out)<=size,"Extra compressed data or decompression beyond pinned length.")
                output.write(out); s.update(out); run_crc=zlib.crc32(out,run_crc); count+=len(out)
        need(dec.eof and not dec.unconsumed_tail and count==size and run_crc==expected_crc,
             "Deflate end, decoded byte count or ZIP CRC32 mismatch.")
    data.unlink()  # remove only our already consumed temporary compressed member
    with dst.open("rb") as f:
        elf=f.read(64)
    need(len(elf)==64 and elf[:7]==b"\x7fELF\x02\x01\x01" and elf[7] in (0,3),"Not a Linux ELF64 little-endian executable.")
    etype,machine,vers,entry,ph,_,_,eh,phent,phnum=struct.unpack_from("<HHIQQQIHHH",elf,16)
    need(etype in (2,3) and machine==62 and vers==1 and entry>0 and eh==64 and phent==56 and
         0<phnum<128 and 64<=ph and ph+phent*phnum<=size,"Unexpected ELF x86_64 loader metadata.")
    dst.chmod(0o700)
    return {"bytes":count,"sha256":s.hexdigest(),"crc32":f"{run_crc:08x}","elf_class":64,"elf_machine":machine,"elf_type":etype}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path,help="Existing empty authorized scratch directory.")
    p.add_argument("central_directory",type=Path,help="Pinned 3656-byte G28 directory metadata.")
    p.add_argument("--prior-reservation",type=int,default=0,help="Previously reserved bytes; count them against the same cap on the separately authorized retry.")
    cfg=p.parse_args()
    need(0<=cfg.prior_reservation<=CAP,"Invalid prior reservation.")
    root=cfg.directory.resolve()
    need(root.is_dir() and not list(root.iterdir()),"Use a fresh, empty directory only.")
    need(shutil.disk_usage(root).free>=1024**3,"Need 1 GiB free scratch before transfer.")
    end_by_member=parse_central(cfg.central_directory)
    reports={}
    dest=root/"templates"
    with tempfile.TemporaryDirectory(prefix=".staged-",dir=root) as d:
        td=Path(d)
        budget=Budget(td,cfg.prior_reservation)
        try:
            budget.head()
            for name in MEMBERS:
                reports[name]=read_member(budget,name,end_by_member[name],td/name)
            dest.mkdir(mode=0o700)
            for name in MEMBERS:
                (td/name).rename(dest/name)
            version=b"4.8.stable\n"
            need(zlib.crc32(version)==0x1a690813,"Generated version marker does not meet observed official metadata.")
            (dest/"version.txt").write_bytes(version)  # marker only, not a downloaded third member
        finally:
            report={"scope":"Scratch-only official platform template intake. No F03 acceptance or gameplay evidence.",
                    "approved_origin":ORIGIN,"etag":ETAG,"full_archive_bytes": ARCHIVE_BYTES,
                    "g28_central_dir_sha256":DIR_SHA,"download_cap_bytes":CAP,
                    "prior_reservation_bytes":cfg.prior_reservation,
                    "reserved_request_body_bytes":budget.reserved,"verified_downloaded_bytes":budget.verified,
                    "ranges":budget.calls,"members":reports,"both_staged":dest.is_dir() and len(reports)==2,
                    "marker_is_local_from_pinned_version":dest.is_dir()}
            (root/"acquisition.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,indent=2,sort_keys=True))

if __name__=="__main__":
    main()
