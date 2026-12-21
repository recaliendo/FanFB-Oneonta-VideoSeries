"""Build a scratch mix on the frame grid, or accept a locked 48 kHz WAV."""
import wave
import subprocess
import json
import re
from .config import require

SAMPLES = 1920  # 48000 / 25


def loudness(path):
    res = subprocess.run(['ffmpeg','-hide_banner','-nostdin','-i',str(path),'-vn',
                          '-af','loudnorm=I=-16:TP=-2:LRA=11:print_format=json',
                          '-f','null','-'],capture_output=True,text=True,check=True)
    return json.loads(res.stderr[res.stderr.rindex('{'):res.stderr.rindex('}')+1])


def prepare(c, tmp):
    voice = c['voice']
    frames = c['render']['frames']
    if voice['mode'] == 'wav':
        p = c['inputs']['wav']
        with wave.open(str(p)) as w:
            require(w.getframerate() == 48000 and w.getnframes() == frames*SAMPLES
                    and w.getnchannels() in (1,2), 'WAV must match timeline exactly')
        return p
    require(voice['voice_id'] in ('rms','slt','kal16'), 'Unapproved scratch voice')
    buf = bytearray(frames*SAMPLES*2)
    end = 0
    for item in c['audio']:
        start = item['start']*SAMPLES*2
        require(type(start) is int and start >= end, 'Audio overlap')
        if 'source' in item:
            source = ['-i',str(c['paths'][item['source']]),'-t',str(item['frames']/25)]
        else:
            require(re.fullmatch(r'[A-Za-z0-9 ,.?!-]+',item['speak']), 'Unsafe filter text')
            source = ['-f','lavfi','-i',f"flite=voice={voice['voice_id']}:text='{item['speak']}'"]
        audio = subprocess.check_output(['ffmpeg','-nostdin','-v','error',*source,'-vn',
            '-af','aresample=48000' if 'source' in item else 'loudnorm=I=-16:LRA=11:TP=-3','-ar','48000','-ac','1','-f','s16le','-'])
        end = start + len(audio)
        require(audio and end <= len(buf), 'Audio overflow')
        if 'source' in item:
            require(len(audio) == item['frames']*SAMPLES*2, 'Truncated source')
        buf[start:end] = audio
    wav = tmp/'prepared.wav'
    with wave.open(str(wav),'wb') as out:
        out.setparams((1,2,48000,0,'NONE','NONE'))
        out.writeframes(buf)
    return wav


TARGET_I = -16.0
CEILING_DB = -1.5


def _chain(gain):
    limit = 10 ** (CEILING_DB / 20)
    # A gentle peak compressor (only loud syllables cross it), then a brickwall for the rest.
    return (f'aresample=192000,volume={gain:.2f}dB,'
            'acompressor=threshold=0.2:ratio=2:attack=5:release=120:knee=6:makeup=1,'
            f'alimiter=limit={limit:.4f}:attack=1:release=60:level=false:asc=1,aresample=48000')


def _measure(wav, chain):
    res = subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-i', str(wav), '-vn', '-af',
                          chain + ',loudnorm=I=-16:TP=-2:LRA=11:print_format=json', '-f', 'null', '-'],
                         capture_output=True, text=True, check=True)
    return float(json.loads(res.stderr[res.stderr.rindex('{'):res.stderr.rindex('}') + 1])['input_i'])


def master_filter(wav):
    """Static gain to -16 LUFS, light peak compression, brickwall at -1.5 dBFS.

    loudnorm's linear mode silently falls back to *dynamic* normalisation whenever the gain it
    needs would push true peak over the ceiling. On a speech take that is a gain rider that
    lifts room tone in every pause (audible "breathing"). A fixed gain keeps the performance's
    own dynamics; the gain is corrected once after measuring the processed result.
    """
    gain = TARGET_I - float(loudness(wav)['input_i'])
    require(-30 < gain < 30, f'Implausible mastering gain {gain:.1f} dB')
    for _ in range(5):   # compression and limiting are nonlinear: converge on the target
        miss = TARGET_I - _measure(wav, _chain(gain))
        if abs(miss) < 0.2:
            break
        gain += miss
    require(abs(miss) < 0.5, f'Mastering missed -16 LUFS by {miss:.1f} dB')
    return _chain(gain)


def master_report(path):
    """Measured loudness, true peak and LRA of a mastered file."""
    m = loudness(path)
    return {k: float(m[k]) for k in ('input_i', 'input_tp', 'input_lra')}
