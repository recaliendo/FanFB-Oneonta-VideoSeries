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


def master_filter(wav):
    m = loudness(wav)
    return ('loudnorm=I=-16:TP=-2:LRA=11:linear=true:'
            f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
            f"offset={m['target_offset']},aresample=48000")
