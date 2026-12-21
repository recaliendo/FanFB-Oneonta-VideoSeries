"""Full-episode renderer: narration-timed edit of host A-roll, cutaways and captions.

  python -m fanfb.episode --episode episodes/<id> --narration private/narration.wav \
      --photos private/photos [--host private/host/host.mp4] --output exports/<name>.mp4

--narration must have its .align.json beside it (fanfb.narration writes both).
--host is the presenter video aligned to that exact narration WAV.
Use --host-source camera for real, unmodified footage of the recorded speaker.
Without --host the A-roll is the approved still portrait and the export is marked DRAFT.
"""
import argparse
import json
import re
import subprocess
import wave
from datetime import datetime, timezone
from decimal import Decimal as D
from fractions import Fraction
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFilter

from . import templates as T
from .config import digest, require, ROOT
from .voice import master_filter

FPS = 25
STILL_REF = ROOT / 'assets/references/Oneonta_Playoffs_Ricky_Flamboyant_Edition.mp4'


class Ctx:
    def __init__(self, ep, photos, align, host_source="synthetic"):
        self.disclosures = T.host_labels(host_source, align.get("voice"))
        self.data = json.loads((ep / 'snapshot.json').read_text(encoding='utf-8'))
        self.facts = json.loads((ep / 'graphics.json').read_text(encoding='utf-8'))
        self.tl = yaml.safe_load((ep / 'timeline.yaml').read_text(encoding='utf-8'))
        self.snapshot_label = self.tl['snapshot_label']
        if self.tl.get('wildcard_snapshot'):
            # A later dated capture supersedes the wildcard rows; the season tables stay as archived.
            later = json.loads((ep / self.tl['wildcard_snapshot']).read_text(encoding='utf-8'))
            self.data = {**self.data, 'wildcard': later['wildcard'], 'picks': later['picks'],
                         'mahomes_projection': later.get('mahomes_projection')}
        self.align = align
        self.lines = {l['id']: l for l in align['lines']}
        self.photos_dir = Path(photos)
        self._photos = {}
        self.photo_files = {}

    def team(self, name):
        return next(t for t in self.data['teams'] if t['name'] == name)

    def schedule(self):
        return sorted((round(D(t['pa']) / self.data['weeks'], 2), t['name']) for t in self.data['teams'])

    def league_avg(self):
        teams = self.data['teams']
        return round(sum(D(t['pa']) for t in teams) / (len(teams) * self.data['weeks']), 2)

    def game(self, key):
        wc = {w['name']: w for w in self.data['wildcard']}
        return {'nick_scott': (wc['Nick'], wc['Scott']), 'james_jay': (wc['James'], wc['Jay'])}[key]

    def photo(self, key):
        if key not in self._photos:
            hits = sorted(self.photos_dir.glob(key + '.*'))
            require(hits, f'Missing photo {key} in {self.photos_dir}')
            self.photo_files[key] = hits[0]
            self._photos[key] = Image.open(hits[0]).convert('RGB')
        return self._photos[key]

    def at(self, anchor, end):
        """Resolve 'L05', 'L05:end', 'L05@word', 'L05@word:end' (+/- seconds) to seconds."""
        if anchor == 'END':
            return end
        m = re.fullmatch(r"(L\d+)(?:@([\w'’-]+))?(:end)?([+-][\d.]+)?", anchor)
        require(m, f'Bad anchor {anchor}')
        line = self.lines[m.group(1)]
        if m.group(2):
            key = m.group(2).lower()
            w = next((w for w in line['words'] if re.sub(r'[^\w\'’-]', '', w['w'].lower()).startswith(key)), None)
            require(w, f'Word {key} not in {line["id"]}')
            t = w['end'] if m.group(3) else w['start']
        else:
            t = line['end'] if m.group(3) else line['start']
        return t + float(m.group(4) or 0)

    def since(self, spec, key, t):
        if key not in spec:
            return None
        r = self.at(spec[key], self.duration) - spec['_t0']
        return None if t < r else t - r


def chunks(align, limit=58):
    """Caption phrases: split each line at punctuation/limit, keeping word timings."""
    out = []
    for line in align['lines']:
        cur = []
        for w in line['words']:
            cur.append(w)
            text = ' '.join(x['w'] for x in cur)
            if len(text) > limit or (w['w'][-1] in '.?!,…:' and len(text) > 28 and w is not line['words'][-1]):
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
    res = []
    for i, c in enumerate(out):
        end = out[i + 1][0]['start'] if i + 1 < len(out) and out[i + 1][0]['start'] - c[-1]['end'] < 0.6 else c[-1]['end'] + 0.25
        res.append((c[0]['start'], end, ' '.join(x['w'] for x in c)))
    return res


def srt(caps):
    def ts(s):
        ms = round(s * 1000)
        return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
    return '\n'.join(f'{i}\n{ts(a)} --> {ts(b)}\n{t}\n' for i, (a, b, t) in enumerate(caps, 1))


HOST_BAND = 1200   # y where the A-roll lower third starts
# Talking-head renders: 720x792 (LatentSync 256 px) or 1080x1188 (512 px on an upscaled portrait).
HOST_SIZES = {('h264', 720, 792), ('h264', 1080, 1188)}


def check_host(host, narration, align, limit=None):
    """Check decoded host timestamps against the actual PCM clock, before encoding."""
    with wave.open(str(narration), 'rb') as wav:
        require(wav.getframerate() == 48000, 'Expected 48 kHz narration')
        samples = wav.getnframes()
    require(samples > 0 and abs(align['duration'] - samples / 48000) <= 0.001
            and align.get('samples', samples) == samples, 'Narration and alignment disagree')
    expected = round(Fraction(samples * FPS, 48000))
    result = subprocess.run([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_frames', '-show_streams',
        '-show_entries', 'stream=codec_name,width,height,time_base,avg_frame_rate:frame=pts',
        '-of', 'json', str(host)], capture_output=True, check=True)
    require(not result.stderr.strip(), 'Host decode errors')
    info = json.loads(result.stdout)
    require(info.get('streams'), 'Missing host video stream')
    stream = info['streams'][0]
    require((stream['codec_name'], stream['width'], stream['height']) in HOST_SIZES,
            'Expected H.264 host at 720x792 or 1080x1188')
    frames = info['frames']
    if limit is None:
        require(len(frames) == expected, f'Expected {expected} host frames, found {len(frames)}')
    else:
        require(len(frames) >= min(expected, round(limit * FPS)), 'Host too short for preview')
    tick = Fraction(stream['time_base'])
    require(Fraction(stream['avg_frame_rate']) == FPS and all(
        'pts' in frame and int(frame['pts']) * tick * FPS == i for i, frame in enumerate(frames)
    ), 'Host must start at zero with continuous 25 fps timestamps')


class HostReader:
    """Sequential frame source for the A-roll (video) or a still portrait (draft)."""

    def __init__(self, host, size=(T.W, T.H)):
        self.size = size
        self.idx = -1
        self.cur = None
        self.proc = None
        cover = f'scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase:flags=lanczos,crop={size[0]}:{size[1]},fps={FPS}'
        if host:
            # The talking-head render is a head-and-shoulders crop (e.g. 720x792). Fill only the band
            # above the lower third (1080x1200) so the face is scaled ~1.5x, not ~2.4x; everything
            # below y=1200 is covered by the lower third and caption rail on A-roll frames.
            top = HOST_BAND
            band = (f'scale={size[0]}:{top}:force_original_aspect_ratio=increase:flags=lanczos,'
                    f'crop={size[0]}:{top},pad={size[0]}:{size[1]}:0:0:color=0x0B1527,fps={FPS}')
            self.proc = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(host), '-vf', band,
                                          '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
        else:
            raw = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-ss', '1', '-i', str(STILL_REF),
                                           '-frames:v', '1', '-vf', cover, '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
            self.still = Image.frombytes('RGB', size, raw)
            # The reference still carries a burned-in caption; soften it so draft captions read cleanly.
            band = self.still.crop((0, 1640, size[0], size[1])).filter(ImageFilter.GaussianBlur(28))
            self.still.paste(band, (0, 1640))

    def frame(self, i):
        if not self.proc:
            return self.still
        n = self.size[0] * self.size[1] * 3
        while self.idx < i:
            buf = self.proc.stdout.read(n)
            require(len(buf) == n, f'Host decode ended before frame {i}')
            self.cur = Image.frombytes('RGB', self.size, buf)
            self.idx += 1
        require(self.cur is not None, 'Host video has no frames')
        return self.cur


def render(episode, narration, photos, output, host=None, limit=None, host_source="synthetic"):
    require(host_source != "camera" or host, "Camera footage requires a host video")
    ep = Path(episode)
    narration = Path(narration)
    align = json.loads(narration.with_suffix('.align.json').read_text(encoding='utf-8'))
    ctx = Ctx(ep, photos, align, host_source)
    duration = align['duration'] + 2.6          # end slate tail after the last line
    ctx.duration = duration
    frames_total = round(duration * FPS)
    if limit is not None:
        require(round(limit * FPS) > 0, 'Preview must cover at least one frame')
        frames_total = min(frames_total, round(limit * FPS))
    shots = []
    for s in ctx.tl['shots']:
        s = dict(s)
        s['_t0'], s['_t1'] = ctx.at(s['from'], duration), ctx.at(s['to'], duration)
        require(s['_t1'] > s['_t0'], f"Empty shot {s}")
        require(s['kind'] in T.SHOTS, f"Unknown shot {s['kind']}")
        shots.append(s)
    for a, b in zip(shots, shots[1:]):
        require(a['_t1'] <= b['_t0'] + 1e-6, f"Overlapping shots {a['kind']} / {b['kind']}")
    for s in shots:                              # preflight: every referenced photo exists
        for key in [s.get('photo')] + list(s.get('photos', [])) + (['Crest'] if s['kind'] == 'endslate' else []):
            if key:
                ctx.photo(key)
    overlays = [dict(o, _t0=ctx.at(o['from'], duration), _t1=ctx.at(o['to'], duration)) for o in ctx.tl['overlays']]
    caps = chunks(align)
    for _, _, cue in caps:
        T.caption_layout(tuple(cue.split()))
    if host:
        check_host(host, narration, align, limit)
    out = Path(output).resolve()
    require(out.is_relative_to(ROOT / 'exports') and out.suffix == '.mp4', 'Use exports/<name>.mp4')
    require(not out.exists(), 'Choose a fresh version')
    out.parent.mkdir(parents=True, exist_ok=True)
    draft = host is None
    reader = HostReader(host)
    cache = {}

    def source(t):
        for s in shots:
            if s['_t0'] <= t < s['_t1']:
                return s
        return None

    def draw(s, t, fi):
        if s is None:
            return reader.frame(fi)
        key = id(s)
        if key in cache:
            return cache[key]
        img, settled = T.SHOTS[s['kind']](ctx, s, t - s['_t0'])
        if settled:
            cache[key] = img
        return img

    tmp = out.with_suffix('.video.mp4')
    enc = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pixel_format', 'rgb24',
                            '-video_size', f'{T.W}x{T.H}', '-framerate', str(FPS), '-i', 'pipe:0',
                            '-vf', 'scale=out_color_matrix=bt709,format=yuv420p', '-colorspace', 'bt709',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264',
                            '-preset', 'medium', '-crf', '18', '-g', '50', str(tmp)], stdin=subprocess.PIPE)
    fade = 0.24
    for fi in range(frames_total):
        t = fi / FPS
        s = source(t)
        img = draw(s, t, fi)
        prev = source(t - fade) if t >= fade else s
        if prev is not s:
            # crossfade from whatever was on screen just before this cut
            k = T.ease((t - (s['_t0'] if s else prev['_t1'])) / fade)
            img = Image.blend(draw(prev, t, fi), img, k)
        img = img.copy()
        banner = False
        if s is None:
            # The approved portrait carries a burned-in lower third and caption from the reference
            # edit. A-roll therefore always wears the series lower third and a navy caption rail.
            active = next((o for o in overlays if o['kind'] == 'lower' and o['_t0'] <= t < o['_t1']), None)
            top, bottom = (active['top'], active.get('bottom')) if active else ctx.tl['default_lower']
            T.lower(img, 1200, top, bottom)
            T.rail(img)
            T.disclosure(img, ctx.disclosures[0])
        for o in overlays:
            if o['_t0'] <= t < o['_t1']:
                if o['kind'] == 'lower':
                    pass                                         # drawn above for A-roll only
                elif o['kind'] == 'banner':
                    T.lower(img, 1560, o['text'], None, big=True)
                    banner = True
        hide = banner or (s and (s['kind'] == 'endslate' or s.get('banner')))
        if not hide:
            cap = next((c for c in caps if c[0] <= t < c[1]), None)
            if cap:
                T.caption(img, cap[2].split())
        if draft:
            d = ImageDraw.Draw(img)
            d.text((T.W - 24, 186), 'DRAFT · STILL HOST · NOT FOR RELEASE', font=T.font(22), anchor='ra', fill=T.GOLD)
        enc.stdin.write(img.tobytes())
    enc.stdin.close()
    require(enc.wait() == 0, 'Video encode failed')
    master = master_filter(narration)
    pad = f'apad=whole_dur={frames_total / FPS}'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(tmp), '-i', str(narration),
                    '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-af', f'{master},{pad},aformat=channel_layouts=stereo',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{frames_total / FPS:.3f}',
                    '-movflags', '+faststart', str(out)], check=True)
    tmp.unlink()
    caps = [c for c in caps if c[0] < frames_total / FPS]
    out.with_suffix('.srt').write_text(srt(caps), encoding='utf-8')
    manifest = dict(
        created_utc=datetime.now(timezone.utc).isoformat(), file=out.name, sha256=digest(out),
        status='DRAFT (still host)' if draft else ('preview' if limit else 'candidate'), frames=frames_total, fps=FPS,
        size=[T.W, T.H], narration=dict(file=narration.name, sha256=digest(narration), voice=align.get('voice')),
        host=dict(file=Path(host).name, sha256=digest(host), source=host_source) if host else 'still portrait from approved reference',
        disclosures=ctx.disclosures,
        photos={k: digest(v) for k, v in ctx.photo_files.items()},
        code={str(p.relative_to(ROOT)): digest(p) for p in sorted((ROOT / 'fanfb').glob('*.py'))},
        fonts={p.name: digest(p) for p in sorted(T.FONTS.glob('*.ttf'))},
        episode={p.name: digest(p) for p in sorted(ep.glob('*')) if p.suffix in ('.yaml', '.json')},
        shots=[{k: v for k, v in s.items() if k in ('kind', 'from', 'to', '_t0', '_t1', 'photo', 'photos')} for s in shots],
        ffmpeg=subprocess.check_output(['ffmpeg', '-version'], text=True).splitlines()[0], cost_usd=0)
    out.with_suffix('.manifest.json').write_text(json.dumps(manifest, indent=1, default=str) + '\n')
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--episode', required=True)
    p.add_argument('--narration', required=True)
    p.add_argument('--photos', required=True)
    p.add_argument('--host')
    p.add_argument('--host-source', choices=('synthetic', 'camera'), default='synthetic',
                   help='Choose camera only for genuine footage of the recorded speaker')
    p.add_argument('--output', required=True)
    p.add_argument('--limit', type=float, help='render only the first N seconds (tests)')
    a = p.parse_args()
    print(render(a.episode, a.narration, a.photos, a.output, a.host, a.limit, a.host_source))
