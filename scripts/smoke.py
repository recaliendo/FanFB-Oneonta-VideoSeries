"""Run twice on the same machine. No private inputs required."""
from pathlib import Path
from subprocess import run, check_output
from hashlib import sha256
import json
from tempfile import TemporaryDirectory

def encode(path):
    run(['ffmpeg','-v','error','-nostdin','-f','lavfi','-i','testsrc2=size=1080x1920:rate=25:duration=2',
         '-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=2',
         '-c:v','libx264','-threads:v','2','-preset','veryfast','-pix_fmt','yuv420p',
         '-c:a','aac','-ac','2','-movflags','+faststart',str(path)],check=True)
    run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'], check=True)
    return sha256(path.read_bytes()).hexdigest()

if __name__ == '__main__':
    out=Path('exports')
    out.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp:
        file=Path(tmp)/'phase0.mp4'
        digest=encode(file)
        if digest!=encode(Path(tmp)/'repeat.mp4'):
            raise RuntimeError('repeat digest mismatch')
        v,a=json.loads(check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))['streams']
        if (v['width'],v['height'],v['nb_frames'],v['avg_frame_rate'],v['codec_name'],v['pix_fmt'],a['codec_name'],a['channels'],a['sample_rate'])!=(1080,1920,'50','25/1','h264','yuv420p','aac',2,'48000'):
            raise RuntimeError('fixture format mismatch')
        file.replace(out/file.name)
        print(json.dumps(dict(sha256=digest, repeat_identical=True, decode_passes=2, frames=50,
                              video='1080x1920 H.264 yuv420p 25 fps',audio='AAC stereo 48000 Hz 440 Hz tone',duration_s=2),indent=2))
