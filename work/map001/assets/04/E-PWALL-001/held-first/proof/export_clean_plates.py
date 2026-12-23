""" losslessly remove path-bearing PNG metadata only; compare identical decoded pixels. """
import argparse, hashlib, io, json, re, struct, time, zlib
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parent.parent
proof=root/"proof"
paths={
 "04_cut_clay":"E-PWALL-001_modeled-fracture_clay.png",
 "05_wrong_flat_cut_clay":"E-PWALL-001_flat-control_clay.png",
 "02_damaged_standing":"E-PWALL-001_damaged_material.png",
 "01_intact_standing":"E-PWALL-001_intact_material.png",
 "03_damaged_reverse":"E-PWALL-001_reverse_material.png",
 "06_destroyed_standing":"E-PWALL-001_remnant_material.png",
 "07_cut_material":"E-PWALL-001_fracture_material_close.png",
}
SCOPE=b"\x89PNG\r\n\x1a\n"
SUSPICIOUS_PATH=re.compile(rb"/(?:workspace|home|tmp|mnt|Users|private|var/tmp)/|[A-Za-z]:[\\\\/]|file://",re.I)
parser=argparse.ArgumentParser()
parser.add_argument("--wait-seconds",type=int,default=0)
parser.add_argument("plates",nargs="*",default=["04_cut_clay","05_wrong_flat_cut_clay"])
args=parser.parse_args()
source=hashlib.sha256((root/"source"/"E-PWALL-001.blend").read_bytes()).hexdigest()
out=proof/"visual_for_dot"
out.mkdir(exist_ok=True)

def h(raw):return hashlib.sha256(raw).hexdigest()
def metadata_blob(tag,data):
    if tag==b"tEXt":
        return data
    if tag==b"zTXt":
        title,bin=data.split(b"\0",1)
        return title+b"\0"+zlib.decompress(bin[1:])
    if tag==b"iTXt":
        title,rem=data.split(b"\0",1)
        flag=rem[0]
        language,translated,bin=rem[2:].split(b"\0",2)
        return b"\0".join([title,language,translated,zlib.decompress(bin) if flag else bin])
    if tag==b"eXIf":
        return data
    return b""

def lossless(raw):
    assert raw.startswith(SCOPE)
    offset=len(SCOPE)
    hit=[]; dest=[SCOPE]; ids=[]
    while offset<len(raw):
        n,tag=struct.unpack_from(">I4s",raw,offset)
        end=offset+n+12
        assert end<=len(raw)
        data=raw[offset+8:end-4]
        assert struct.unpack_from(">I",raw,end-4)[0]==(zlib.crc32(tag+data)&0xffffffff)
        if SUSPICIOUS_PATH.search(metadata_blob(tag,data)):
            hit.append(tag.decode("ascii"))
        else:
            dest.append(raw[offset:end])
        if tag==b"IDAT": ids.append(data)
        offset=end
        if tag==b"IEND":break
    assert offset==len(raw)
    return b"".join(dest),hit,h(b"".join(ids))

def ready():
    try:
        r=json.loads((proof/"render_receipts.json").read_text())
        picks={k:r[k] for k in args.plates}
        if all(x["input_scene_sha256"]==source and x["max_spp"]==64 and x["resolution"]==[1152,864] and
            h((root/x["path"]).read_bytes())==x["sha256"] for x in picks.values()):
            return picks
    except (FileNotFoundError,KeyError,json.JSONDecodeError):
        pass
    return None
deadline=time.monotonic()+args.wait_seconds
while (picks:=ready()) is None and time.monotonic()<deadline:
    time.sleep(2)
assert picks,"not all exact corrected high-sample evidence is ready"
if len(picks)==2 and all(x["clay_all_material_override"] for x in picks.values()):
    a,b=picks.values()
    assert a["camera_matrix_blender"]==b["camera_matrix_blender"] and a["lens_mm"]==b["lens_mm"]
report={}
for k,rec in picks.items():
    raw=(root/rec["path"]).read_bytes()
    cleaned,removed,idat=lossless(raw)
    sample_a=Image.open(io.BytesIO(raw)); sample_b=Image.open(io.BytesIO(cleaned))
    assert sample_a.size==sample_b.size and sample_a.mode==sample_b.mode
    assert sample_a.tobytes()==sample_b.tobytes()
    file=out/paths[k]
    file.write_bytes(cleaned)
    report[k]={"file":file.name,"sha256":h(cleaned),"exact_decoded_pixels_sha256":h(sample_a.tobytes()),
        "removed_only_path_bearing_metadata_chunks":removed,"original_sha256":h(raw),"identical_idat_sha256":idat,
        "resolution":list(sample_a.size),"sample_cap":rec["max_spp"],"minimum_adaptive_samples":rec["min_adaptive_spp"]}
receipt_name = ("all_plates_receipt.json" if len(report)==len(paths)
                else "clay_pair_receipt.json" if len(report)==2 and all(x["clay_all_material_override"] for x in picks.values())
                else args.plates[0]+"_receipt.json")
(out/receipt_name).write_text(
  json.dumps({"source_sha256":source,"renderer":"Blender Cycles CPU, not a Godot screen capture","files":report},indent=2)+"\n")
print(json.dumps(report,indent=2))
