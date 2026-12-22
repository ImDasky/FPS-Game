#!/usr/bin/env python3
"""Launch the audited production Relay Linux export in two local windows and one headless authority."""
from __future__ import annotations
import contextlib
import ipaddress
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time

from terminal_capture import launch_with_log

HOST = "127.0.0.1"
ARTIFACTS = Path(__file__).resolve().parent / "production"
BINARY = ARTIFACTS / "relay-linux"
PACK = ARTIFACTS / "relay-linux.pck"


def sockets_owned(pid):
    """Check actual process-owned UDP addresses. Loopback is mandatory for all three roles."""
    fd = Path(f"/proc/{pid}/fd")
    ids = set()
    for path in fd.iterdir():
        try: link = os.readlink(path)
        except FileNotFoundError: continue
        if link.startswith("socket:["): ids.add(link[8:-1])
    result = []
    for file in ("udp","udp6"):
        table = Path(f"/proc/{pid}/net/{file}")
        if not table.is_file(): continue
        for line in table.read_text().splitlines()[1:]:
            cols = line.split()
            if cols[9] not in ids: continue
            addr, port = cols[1].split(":")
            raw = b"".join(bytes.fromhex(addr[i:i+8])[::-1] for i in range(0,len(addr),8))
            ip = ipaddress.ip_address(raw)
            if ip.version == 6 and ip.ipv4_mapped is not None: ip = ip.ipv4_mapped
            result.append((str(ip),int(port,16)))
    return sorted(result)


def launch():
    if not sys.platform.startswith("linux") or not BINARY.is_file() or not os.access(BINARY,os.X_OK) or not PACK.is_file():
        raise RuntimeError("Run beside the audited Linux production folder containing relay-linux and relay-linux.pck")
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        raise RuntimeError("A local graphical session is required to play; the verification runner is a separate headless test")
    with tempfile.TemporaryDirectory(prefix="relay-local-play-") as work,contextlib.ExitStack() as done:
        tmp = Path(work)
        pids = []
        readers = []
        env = dict(os.environ)
        env["RELAY_READY_FLAG"] = str(tmp/"ports_verified")
        env.pop("RELAY_QA_COMMAND",None)
        env.pop("G21_MODE",None)
        held=[done.enter_context(socket.socket(socket.AF_INET, socket.SOCK_DGRAM)) for _ in range(3)]
        for s in held:s.bind((HOST,0))
        ports=[s.getsockname()[1] for s in held]
        try:
            for i,role in enumerate(("authority","client","client")):
                held[i].close()
                log=tmp/f"role{i}.log"
                options=[str(BINARY)]
                if i==0:options+=["--headless"]
                else:options+=["--rendering-method","gl_compatibility","--audio-driver","Dummy","--resolution","960x540","--position",f"{40+i*55},{60+i*45}"]
                options+=["--",f"--role={role}",f"--port={ports[0]}"]
                if i:options.append(f"--bind-port={ports[i]}")
                p,reader=launch_with_log(options,log,cwd=ARTIFACTS,env=env)
                pids.append(p);readers.append(reader)
                target='"event":"ready"' if i==0 else '"event":"connected"'
                deadline=time.monotonic()+15
                while p.poll() is None and time.monotonic()<deadline and (not log.exists() or target not in log.read_text(errors="replace")):time.sleep(.02)
                if not log.exists() or target not in log.read_text(errors="replace") or sockets_owned(p.pid)!=[(HOST,ports[i])]:
                    raise RuntimeError(f"{role} could not start loopback safely\n"+(log.read_text(errors="replace")[-1000:] if log.exists() else ""))
            (tmp/"ports_verified").touch()
            print("Relay local play · click to look, WASD to move, Esc releases mouse. Close both windows to quit.",flush=True)
            while any(p.poll() is None for p in pids[1:]):time.sleep(.2)
        finally:
            for p in pids:
                if p.poll() is None:p.terminate()
            for p in pids:
                try:p.wait(timeout=3)
                except subprocess.TimeoutExpired:p.kill();p.wait()
            for reader in readers:reader.join(2)

if __name__ == "__main__":
    try:launch()
    except KeyboardInterrupt:pass
    except (OSError, RuntimeError) as e:raise SystemExit(str(e))
