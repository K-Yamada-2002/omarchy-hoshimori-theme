#!/usr/bin/python3 -B
"""Hoshimori, 24 December 2026 in Tokyo. No desktop or user config access."""
import os
from datetime import datetime, timedelta
from multiprocessing import get_context
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'sky'))
from kasane import get_sky, render

def draw(index):
    when = datetime.fromisoformat('2026-12-24T00:00+09:00') + timedelta(minutes=index*5)
    frame = render(get_sky(when,ROOT/'sky/location.toml'),'courtyard')
    frame.save(f'{index:03}.png',compress_level=1)

if __name__ == '__main__':
    out = ROOT/'media'
    out.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp:
        os.chdir(tmp)
        with get_context("fork").Pool(8) as pool:
            for i,_ in enumerate(pool.imap(draw,range(288)),1):
                if i%24==0:
                    print(i,'/ 288',flush=True)
        subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','12','-i','%03d.png',
            '-vf','framerate=fps=24:interp_start=0:interp_end=255:scene=100,format=yuv420p',
            '-c:v','libx264','-threads','6','-crf','15','-preset','fast','-movflags','+faststart',
            '-metadata','title=Hoshimori • Tokyo, 24 December 2026 | Kasane',str(out/'hoshimori.mp4')],check=True)
