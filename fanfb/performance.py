"""Proof only. Play the intact published reaction, with its original timing."""
from subprocess import run
from .config import require


def archive(path, frames, tmp):
    pattern = tmp/'reaction-%04d.png'
    run(['ffmpeg','-nostdin','-v','error','-i',str(path),'-vf','fps=25,scale=1008:1344',
         '-frames:v',str(frames),str(pattern)],check=True)
    paths = [tmp/f'reaction-{i+1:04d}.png' for i in range(frames)]
    require(all(p.is_file() for p in paths),'Reference too short')
    return paths
