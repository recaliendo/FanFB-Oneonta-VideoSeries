from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import yaml

ROOT = Path.cwd().resolve()


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def local(path):
    p = Path(path).resolve()
    require(p.is_relative_to(ROOT) and p.is_file(), f"Missing or external input: {path}")
    return p


def probe(path):
    return json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)]))


def destination(path):
    out = Path(path).resolve()
    require(out.is_relative_to(ROOT / 'exports') and out.suffix == '.mp4',
            'Use exports/ and an .mp4 name')
    for ext in ('.mp4', '.manifest.json', '.srt', '.qa.json'):
        require(not out.with_suffix(ext).exists(), 'Choose a fresh version')
    return out


def load(config, backend=None):
    path = local(config)
    c = yaml.safe_load(path.read_text())
    require(isinstance(c, dict) and c.get('schema') == 1 and c.get('mode') == 'proof',
            'This build supports schema 1 proofs only')
    require((backend or c['backend']) == 'local', 'Unvalidated backend')
    r = c['render']
    require((r['width'], r['height'], r['fps']) == (1080, 1920, 25)
            and type(r['frames']) is int and 0 < r['frames'] <= 15000
            and 0 <= r['crf'] <= 30, 'Invalid render profile')
    require(c['title'].strip() and c['voice']['mode'] in ('scratch', 'wav'), 'Title or voice mode')
    c['inputs'] = {k: local(path.parent / c[k]) for k in ('script', 'assets', 'statistics')}
    c['inputs']['config'] = path
    assets = json.loads(c['inputs']['assets'].read_text())
    names = {c['host_ref']}
    last = 0
    for start, end, kind, *asset in c['shots']:
        require(type(start) is int and type(end) is int and start == last < end, 'Shot gap or overlap')
        require(kind in ('title', 'standings', 'scoring', 'chart', 'reference', 'photo'), 'Shot kind')
        require(len(asset) == int(kind in ('chart','reference','photo')), 'Shot asset count')
        names.update(asset)
        last = end
    require(last == r['frames'], 'Wrong shot duration')
    if c['voice']['mode'] == 'scratch':
        names.update(row['source'] for row in c['audio'] if 'source' in row)
    else:
        c['inputs']['wav'] = local(c['voice']['wav'])
        require(digest(c['inputs']['wav']) == c['voice']['sha256'], 'WAV hash mismatch')
    c['paths'] = {}
    for key in sorted(names):
        entry = assets[key]
        p = local(entry['path'])
        require(digest(p) == entry['sha256'], f'Asset hash mismatch: {key}')
        c['paths'][key] = p
    script = ' '.join(c['inputs']['script'].read_text().replace('*','').split())
    last = 0
    for start, end, words in c['captions']:
        require(type(start) is int and type(end) is int and last <= start < end <= r['frames']
                and words.strip() and words in script, 'Caption text or timing invalid')
        last = end
    require(last, 'Empty captions')
    data = json.loads(c['inputs']['statistics'].read_text())
    c['data'] = data
    teams = data['teams']
    require(len(teams) >= 2 and [t['seed'] for t in teams] == list(range(1,len(teams)+1))
            and len(set(t['name'] for t in teams)) == len(teams), 'Invalid standings')
    for t in teams:
        record = list(map(int,t['record'].split('-')))
        require(len(record) == 3 and min(record) >= 0 and sum(record) == data['weeks'] > 0
                and all(Decimal(t[k]).is_finite() and Decimal(t[k]) >= 0 for k in ('pf','pa')),
                'Invalid record or points')
    require(sum(Decimal(t['pf'])-Decimal(t['pa']) for t in teams) == 0, 'PF/PA mismatch')
    games = data['wildcard']
    require(len(games)%2 == 0 and data['status'] == 'archived in progress', 'Invalid snapshot')
    for a,b in zip(games[::2],games[1::2]):
        require(a['odds']+b['odds'] == 100, 'Probability mismatch')
        for side in (a,b):
            require(0 <= side['odds'] <= 100 and side['name'] in {t['name'] for t in teams}
                    and all(Decimal(side[k]).is_finite() for k in ('actual','projection')), 'Bad score')
    return c
