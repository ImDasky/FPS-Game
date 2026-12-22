#!/usr/bin/env python3
"""Observe long-lived official release stdout without changing bytes/settings or loading code into the game."""
from __future__ import annotations
import errno
import os
from pathlib import Path
import subprocess
import threading
import tty


def launch_with_log(argv, log: Path, **kwargs):
    # Official Godot release does not forcibly flush print to a pipe. A private
    # stdout terminal uses ordinary terminal line buffering, no project override.
    read_fd, tty_fd = os.openpty()
    try:
        tty.setraw(tty_fd)
        proc = subprocess.Popen(argv, stdout=tty_fd, stderr=tty_fd, stdin=subprocess.DEVNULL, **kwargs)
    except BaseException:
        os.close(read_fd)
        raise
    finally:
        os.close(tty_fd)

    def consume():
        try:
            with log.open("wb", buffering=0) as out:
                while True:
                    try:
                        block = os.read(read_fd, 16384)
                    except OSError as exc:
                        if exc.errno == errno.EIO: break  # Linux terminal closed.
                        raise
                    if not block: break
                    out.write(block)
        finally:
            os.close(read_fd)

    reader = threading.Thread(target=consume, daemon=True)
    reader.start()
    return proc, reader
