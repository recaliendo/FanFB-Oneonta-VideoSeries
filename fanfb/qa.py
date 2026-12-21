"""Verify a private render, its subtitles and corresponding working tree."""
import argparse
import json
import subprocess
from pathlib import Path
from .config import probe, digest, local, require
from .voice import loudness
from .composite import FONTS


def verify(manifest):
    path = local(manifest)
    m = json.loads(path.read_text())
    p = local(path.parent/m['file'])
    require(digest(p) == m['sha256'], 'Video changed')
    require(digest(p.with_suffix('.srt')) == m['srt_sha256'], 'Captions changed')
    for name,checksum in m['inputs'].items():
        require(digest(local(name)) == checksum, f'Changed input: {name}')
    for name,checksum in m['fonts'].items():
        require(digest(FONTS/name) == checksum, f'Changed font: {name}')
    v,a = probe(p)['streams']
    n = m['render']['frames']
    require((v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['avg_frame_rate'],int(v['nb_frames']))
            == ('h264',1080,1920,'yuv420p','25/1',n),'Video profile mismatch')
    require((a['codec_name'],a['channels'],a['sample_rate'])==('aac',2,'48000'),'Audio profile')
    require(abs(float(a['duration'])-n/25)<0.04, 'Audio drift')
    raw = p.read_bytes()
    require(0 < raw.find(b'moov') < raw.find(b'mdat'), 'Fast start missing')
    pts = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','packet=pts_time','-of','csv=p=0',str(p)],text=True)
    require(sorted(map(float,pts.split()))==[i/25 for i in range(n)], 'Frame cadence')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(p),'-map','0','-f','null','-'],check=True)
    for pos in (0,n//2,n-1):
        data = subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(pos/25),
            '-i',str(p),'-frames:v','1','-vf','scale=90:160','-f','rawvideo','-'])
        require(data,'Seek failure')
    levels = loudness(p)
    lu,peak = float(levels['input_i']),float(levels['input_tp'])
    report = dict(scope='Phase 1 compositor excerpt only',sha256=m['sha256'],frames=n,seconds=n/25,
        video='1080x1920 H.264 yuv420p 25 CFR',audio='stereo AAC 48000 Hz',
        integrated_lufs=lu,true_peak_dbtp=peak,full_decode=True,faststart=True,seeks=3,
        sync='Not evaluated. No new host performance.',release=False)
    print(json.dumps(report,indent=2))
    require(-17<=lu<=-15 and peak<=-1, 'Mastering outside target')
    p.with_suffix('.qa.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',required=True)
    verify(parser.parse_args().manifest)
