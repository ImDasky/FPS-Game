"""Stage exact existing Map001 source asset dependencies for detached Godot digital test.
No duplicate WAV in Git; run from repository root with explicit output directory. No main, host or game modifications.
"""
from pathlib import Path
import argparse,shutil,hashlib,json
ap=argparse.ArgumentParser();ap.add_argument('repo',type=Path);ap.add_argument('out',type=Path);args=ap.parse_args();root=args.repo.resolve();dst=args.out.resolve();dst.mkdir(parents=True,exist_ok=True);(dst/'audio').mkdir(exist_ok=True)
fixtures=Path(__file__).resolve().parent
for f in ['project.godot','AmbienceReceiving.tscn','ambience_receiver.gd','verify_receiving.gd']:shutil.copy2(fixtures/f,dst/f)
rows={}
for id,scene,wav in [('N-HUM-001','AudioHum.tscn','SFX_URB_Electrical_Hum_001.wav'),('N-OUT-001','CityBed.tscn','SFX_URB_QuietCityBed_001.wav'),('N-INTERIOR_AMBIENT-001','LobbyBed.tscn','SFX_URB_QuietLobby_001.wav')]:
 src=root/'work/map001/assets/06'/id;src=(src/'revision-r2'/'production') if id in ('N-HUM-001','N-OUT-001') else (src/'production');
 for rel in [scene,'audio/'+wav,'audio/'+wav+'.import']:
  f=src/rel;assert f.is_file(),f;shutil.copy2(f,dst/rel);rows[str(Path(id)/rel)]=hashlib.sha256(f.read_bytes()).hexdigest()
(dst/'staged_dependency_sha256.json').write_text(json.dumps(rows,indent=2));print('staged nine original dependency files; use Godot 4.8 --headless --audio-driver Dummy --script verify_receiving.gd after import; no device audition or map placement claim')
