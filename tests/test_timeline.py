import json
import re
import unittest
from decimal import Decimal as D
from pathlib import Path

import yaml

from fanfb import templates as T
from fanfb.episode import Ctx, chunks
from fanfb.narration import spread

E = Path('episodes/2026-W15-regular-season-recap-wildcard-live')
NARR = yaml.safe_load((E / 'narration.yaml').read_text())
FACTS = json.loads((E / 'graphics.json').read_text())
PROMPT = (E / 'CODEX_PRODUCTION_PROMPT.md').read_text()
REVISION = (E / 'revision_v02.md').read_text()
RESULTS = next(Path('data/2026').glob('*Results*')).read_text()
BOOK = next(Path('data/2026').glob('*Book*')).read_text()


def norm(s):
    return re.sub(r'[^a-z0-9%.]+', ' ', s.lower().replace('’', "'")).strip()


def fake_align():
    t, lines = 0.5, []
    for l in NARR['lines']:
        d = 0.08 * len(l['text'])
        lines.append(dict(id=l['id'], text=l['text'], start=t, end=t + d, words=spread(l['text'], t, t + d)))
        t += d + l['pause']
    return dict(duration=t + 0.6, lines=lines)


class Timeline(unittest.TestCase):
    def test_narration_is_locked_dialogue(self):
        block = r'\*\*Narration \(verbatim\):\*\*\n\n“(.*?)”\n'
        # Scenes 1-7 from the production prompt; scenes 8-10 from Ricky's Dec 21 revision.
        locked = re.findall(block, PROMPT, re.S)[:7] + re.findall(block, REVISION, re.S)
        self.assertEqual(len(locked), 10)
        self.assertEqual(norm(' '.join(locked)), norm(' '.join(l['text'] for l in NARR['lines'])))
        self.assertEqual(len({l['id'] for l in NARR['lines']}), len(NARR['lines']))

    def test_anchors_resolve_without_overlap(self):
        ctx = Ctx(E, 'private/photos', fake_align())
        ctx.duration = fake_align()['duration'] + 2.6
        shots = [(ctx.at(s['from'], ctx.duration), ctx.at(s['to'], ctx.duration), s['kind']) for s in ctx.tl['shots']]
        for a, b, k in shots:
            self.assertLess(a, b, k)
            self.assertIn(k, T.SHOTS)
        for (a0, a1, _), (b0, b1, _) in zip(shots, shots[1:]):
            self.assertLessEqual(a1, b0 + 1e-6)
        for o in ctx.tl['overlays']:
            self.assertLess(ctx.at(o['from'], ctx.duration), ctx.at(o['to'], ctx.duration))
        self.assertEqual(shots[-1][2], 'endslate')

    def test_captions_cover_every_word(self):
        caps = chunks(fake_align())
        self.assertEqual(norm(' '.join(c[2] for c in caps)), norm(' '.join(l['text'] for l in NARR['lines'])))
        for a, b, text in caps:
            self.assertLess(a, b)
            self.assertLessEqual(len(text), 70)
            size, lines = T.caption_layout(tuple(text.split()))
            self.assertEqual(' '.join(lines), text)
            self.assertLessEqual(len(lines), 2)
            self.assertTrue(all(T.font(size).getlength(line) <= 900 for line in lines))

    def test_graphics_facts_match_sources(self):
        f = FACTS
        self.assertRegex(RESULTS, rf"Make Allen Great Again \| {f['lem_w1']['james']} \| {f['lem_w1']['lem']} \| [^|]+ \| {f['lem_w1']['margin']}")
        self.assertRegex(RESULTS, rf"Welcome2thadick \| {f['margin']['w']} \| {f['margin']['l']} \| PlayoffRetardant")
        self.assertIn(f['james_high']['score'], RESULTS)
        self.assertIn(f['jay_low']['score'], RESULTS)
        self.assertRegex(BOOK, rf"MANziel UP !.*Week {f['td_record']['record_week']}, Season {f['td_record']['record_season']}\s*\| {f['td_record']['record']}")
        self.assertRegex(BOOK, rf"Make Allen Great Again.*Week 14\s*\| {f['td_record']['james']}")
        self.assertEqual(D(f['lem_w1']['james']) - D(f['lem_w1']['lem']), D(f['lem_w1']['margin']))
        self.assertEqual(D(f['margin']['w']) - D(f['margin']['l']), D('0.02'))

    def test_dec21_wildcard_snapshot(self):
        ctx = Ctx(E, 'private/photos', fake_align())
        w = {x['name']: x for x in ctx.data['wildcard']}
        self.assertEqual(D(w['Nick']['actual']) - D(w['Scott']['actual']), D('1.92'))
        self.assertEqual(D(w['Scott']['projection']) - D(w['Nick']['projection']), D('19.81'))
        self.assertEqual(D(w['James']['actual']) - D(w['Jay']['actual']), D('38.72'))
        self.assertEqual(w['Nick']['odds'] + w['Scott']['odds'], 100)
        self.assertTrue(w['James']['final'] and w['Jay']['final'])
        self.assertFalse(w['Nick']['final'] or w['Scott']['final'])
        self.assertEqual(w['Scott']['remaining'], ['Mahomes'])
        for x in ctx.data['picks']:
            self.assertIn(x, w)

    def test_schedule_chart_matches_brief(self):
        ctx = Ctx(E, 'private/photos', fake_align())
        rows = ctx.schedule()
        table = [(D(v), n) for n, v in re.findall(r'^\| \d+\s*\| (\w+)\s*\| (\d+\.\d+)\s*\|$', PROMPT, re.M)]
        self.assertEqual(rows, table)
        self.assertEqual(ctx.league_avg(), D('139.18'))
        self.assertEqual(ctx.league_avg() - rows[0][0], D('12.61'))


if __name__ == '__main__':
    unittest.main()
