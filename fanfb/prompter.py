"""Build a self-contained camera prompter from the approved episode text.

The generated file contains no private audio, transcript or alignment data.
"""
import argparse
import json
from pathlib import Path

import yaml

from .config import ROOT, require


def read_prompt(episode):
    episode = Path(episode)
    data = json.loads((episode / 'camera.json').read_text(encoding='utf-8'))
    script = yaml.safe_load((episode / 'narration.yaml').read_text(encoding='utf-8'))
    require(script['source'] == 'performance', 'Select a recorded performance')
    lines = script['lines']
    ids = [line['id'] for line in lines]
    require(len(ids) == len(set(ids)) and ids[0] in data['sections']
            and set(data['sections']) <= set(ids), 'Check scene and line IDs')
    start, stop = data['review']
    require(0 <= start < stop <= data['duration'], 'Invalid review range')
    # Keep source timestamps out of the file. Pacing here is only a reading aid.
    # Recording needs the real alignment and the matching WAV on the host's device.
    data['lines'] = [dict(id=l['id'], text=l['text'],
                          weight=round(l['src'][1] - l['src'][0] + l['pause'], 3))
                     for l in lines]
    return data


def make_page(episode):
    payload = json.dumps(read_prompt(episode), ensure_ascii=False).replace('<', r'\u003c')
    template = Path(__file__).with_name('prompter.html').read_text(encoding='utf-8')
    return template.replace('<!--PROMPT_DATA-->', payload)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--episode', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    require(out.is_relative_to(ROOT / 'exports') and out.suffix == '.html', 'Use exports/<name>.html')
    page = make_page(args.episode)
    out.parent.mkdir(exist_ok=True, parents=True)
    with out.open('x', encoding='utf-8') as f:
        f.write(page)
    print(out)
