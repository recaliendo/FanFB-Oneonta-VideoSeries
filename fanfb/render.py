"""Generate a watermarked compositor proof. Use from the repository root."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import Popen, check_output
from .config import load, digest, destination, require, ROOT
from .voice import prepare, master_filter
from .alignment import srt
from .composite import frames, FONTS


def render(config, backend, output):
    dest = destination(output)
    c = load(config, backend)
    dest.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=dest.parent) as scratch:
        tmp = Path(scratch)
        wav = prepare(c,tmp)
        movie = tmp/dest.name
        args = ['ffmpeg','-nostdin','-v','error','-f','rawvideo','-pixel_format','rgb24',
                '-video_size','1080x1920','-framerate','25','-i','pipe:0','-i',str(wav),
                '-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709,format=yuv420p',
                '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                '-c:v','libx264','-threads:v','4','-crf',str(c['render']['crf']),'-preset','fast',
                '-af',master_filter(wav),'-c:a','aac','-b:a','192k','-ar','48000','-ac','2',
                '-movflags','+faststart',str(movie)]
        with Popen(args,stdin=-1) as proc:
            with proc.stdin:
                for pixels in frames(c,tmp):
                    proc.stdin.write(pixels)
            require(proc.wait()==0,'Encode failed')
        subtitles = movie.with_suffix('.srt')
        subtitles.write_text(srt(c['captions']),encoding='utf-8')
        inputs = list(c['inputs'].values()) + list(c['paths'].values()) + sorted((ROOT/'fanfb').glob('*.py'))
        report = dict(created_utc=datetime.now(timezone.utc).isoformat(),title=c['title'], status='Phase 1 excerpt only', backend='local',
            render=c['render'], file=dest.name, sha256=digest(movie), srt_sha256=digest(subtitles),
            prepared_audio_sha256=digest(wav), voice=c['voice']['mode'],
            config=str(c['inputs']['config'].relative_to(ROOT)), inputs={str(p.relative_to(ROOT)):digest(p) for p in inputs},
            fonts={p:digest(FONTS/p) for p in ('DejaVuSerifCondensed-Bold.ttf','DejaVuSans-Bold.ttf')},
            ffmpeg=check_output(['ffmpeg','-version'],text=True).splitlines()[0],cost_usd=0)
        movie.with_suffix('.manifest.json').write_text(json.dumps(report,indent=2)+'\n')
        destination(dest)
        for p in (movie,subtitles,movie.with_suffix('.manifest.json')):
            p.rename(dest.parent/p.name)
        print(dest)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',required=True)
    parser.add_argument('--backend',choices=['local'])
    parser.add_argument('--output',required=True)
    render(**vars(parser.parse_args()))
