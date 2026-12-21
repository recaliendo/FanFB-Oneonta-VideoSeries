import json
import re
import unittest
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
from tempfile import TemporaryDirectory
import yaml

from fanfb.config import destination, load, digest
from fanfb.alignment import srt

E=Path('episodes/2026-W15-regular-season-recap-wildcard-live')
CFG=yaml.safe_load((E/'episode.yaml').read_text())
DATA=json.loads((E/'snapshot.json').read_text())
PROMPT=(E/'CODEX_PRODUCTION_PROMPT.md').read_text()
BOOK=next(Path('data/2026').glob('*Book*')).read_text()


class Episode(unittest.TestCase):
    def test_locked_script(self):
        lines=re.findall(r'\*\*Narration \(verbatim\):\*\*\n\n“(.*?)”\n',PROMPT,re.S)
        self.assertEqual(len(lines),10)
        rows=(E/'script.md').read_text().strip().split('## ')[1:]
        self.assertEqual([r.split('\n\n',1)[1].strip() for r in rows],lines)

    def test_all_games(self):
        results=next(Path('data/2026').glob('*Results*')).read_text().split('## 2.')[0]
        wins,pf,pa=Counter(),Counter(),Counter()
        games={}
        for line in results.splitlines():
            if line.startswith('### Week '):
                week=int(line.split()[2])
                games[week]=[]
            if re.search(r'^\| [^|]+ \| \d+\.\d+ \| \d+\.\d+ \|',line):
                a,x,y,b,m=map(str.strip,line.strip('|').split('|'))
                self.assertEqual(D(x)-D(y),D(m))
                self.assertGreater(D(m),0)
                wins[a]+=1
                pf[a]+=D(x)
                pf[b]+=D(y)
                pa[a]+=D(y)
                pa[b]+=D(x)
                games[week].append((a,x,y,b,m))
        self.assertEqual(len(games),14)
        for week in games.values():
            self.assertCountEqual([name for a,_,_,b,_ in week for name in (a,b)],list(pf))
        standings=Path('Standings 2026-27 with Names').read_text().replace('’',"'")
        for t in DATA['teams']:
            k=t['team']
            self.assertIn('\t'.join([k,t['record'],t['pf'],t['pa']]),standings)
            self.assertEqual((wins[k],pf[k],pa[k]),(int(t['record'].split('-')[0]),D(t['pf']),D(t['pa'])))
        self.assertIn(('Welcome2thadick','160.22','160.20','PlayoffRetardant','0.02'),games[10])
        self.assertIn(('Make Allen Great Again','203.34','90.52','Gay for MAYE!','112.82'),games[1])
        self.assertIn('210.78',[g[1] for g in games[5]])
        self.assertIn('58.38',[g[2] for g in games[9]])

    def test_schedule_and_records(self):
        teams=DATA['teams']
        ranked=sorted((round(D(t['pa'])/14,2),t['name']) for t in teams)
        self.assertEqual(ranked,[(D(val),name) for name,val in re.findall(
            r'^\| \d+\s*\| (\w+)\s*\| (\d+\.\d+)\s*\|$',PROMPT,re.M)])
        avg=round(sum(D(t['pa']) for t in teams)/140,2)
        self.assertEqual((avg,avg-ranked[0][0]),(D('139.18'),D('12.61')))
        self.assertEqual(D(teams[0]['pf'])-D(teams[1]['pf']),D('17.06'))
        self.assertRegex(BOOK,r'MANziel UP !.*Week 10, Season 2014\s*\| 17')
        self.assertRegex(BOOK,r'Make Allen Great Again.*Week 14\s*\| 16')
        self.assertRegex(BOOK,r'Jack n’ Goff.*Week 9.*\| 0 ')
        self.assertRegex(BOOK,r'Welcome2thadick.*Week 10, Season 2026.*\| 0.02')

    def test_wildcard(self):
        n,s,j,y=DATA['wildcard']
        for a,b,gap,edge,left in [(n,s,'4.32','-1.89',3),(j,y,'25.90','20.59',2)]:
            self.assertEqual(D(a['actual'])-D(b['actual']),D(gap))
            self.assertEqual(D(a['projection'])-D(b['projection']),D(edge))
            self.assertEqual(a['odds']+b['odds'],100)
            for side in (a,b):
                self.assertEqual(len(side['remaining']),left)
                self.assertTrue(any(all(str(side[k]) in line for k in ('name','actual','projection','odds'))
                                    for line in PROMPT.splitlines() if line.startswith('|')))
        self.assertEqual(DATA['picks'],[s['name'],j['name']])

    def test_snapshot_reconciliation(self):
        season = next(Path('data/2026').glob('*Results*')).read_text(encoding='utf-8')
        table = season.split('## 2.')[1].split('## 3.')[0]
        earlier = season.split('## 3.')[1].split('### Quarterfinal outlook')[0]
        qa = (E/'QA.md').read_text(encoding='utf-8')
        cues = json.loads((E/'cues.json').read_text(encoding='utf-8'))
        teams = {row['name']: row for row in DATA['teams']}
        self.assertEqual(len(teams), 10)
        for team in teams.values():
            wins, losses, ties = team['record'].split('-')
            self.assertEqual(ties, '0')
            prefix = f"| {team['seed']} | {team['team']} | {wins}–{losses} |"
            matches = [line for line in table.splitlines() if line.startswith(prefix)]
            self.assertEqual(len(matches), 1, team['name'])
            self.assertTrue(matches[0].endswith(f"| {team['pf']} | {team['pa']} |"))
        for row in DATA['wildcard']:
            name = row['name']
            team = teams[name]
            prefix = f"| {team['seed']} | {team['team']} | {row['actual']} | "
            matches = [line for line in earlier.splitlines() if line.startswith(prefix)]
            self.assertEqual(len(matches), 1, name)
            projection = matches[0][len(prefix):].split(' |')[0]
            self.assertIn(f"| {name} | {row['actual']} | {projection} | {row['projection']} |", qa)
            caption = f"{name} {row['actual']} actual / {row['projection']} projected / {row['odds']}%"
            self.assertTrue(any(caption in cue['edit'] for cue in cues), name)

    def test_paths(self):
        for name in ('../episode.mp4','exports/proof.mov','assets/references/test.mp4'):
            with self.assertRaises(ValueError):
                destination(name)

    def test_invalid_timelines_and_assets(self):
        with TemporaryDirectory(dir=E) as tmp:
            f=Path(tmp)/'config.yaml'
            cfg=dict(CFG,script='../script.md',assets='../assets.json',statistics='../snapshot.json')
            for updates in [dict(schema=2),dict(shots=[[0,1,'title']]),dict(host_ref='absent'),
                            dict(shots=[[1,475,'title']]),dict(render=dict(CFG['render'],fps=30)),
                            dict(backend='unknown'),dict(voice=dict(mode='wav',wav='missing.wav'))]:
                f.write_text(yaml.safe_dump(dict(cfg,**updates)))
                with self.assertRaises((ValueError,KeyError)):
                    load(f)

    def test_public_reference_fixture(self):
        with TemporaryDirectory(dir=E) as tmp:
            f=Path(tmp)/'config.yaml'
            cfg=dict(CFG,script='../script.md',assets='../assets.json',statistics='../snapshot.json',
                     shots=[[0,475,'title']])
            f.write_text(yaml.safe_dump(cfg))
            self.assertEqual(load(f)['title'],CFG['title'])
            assets=json.loads((E/'assets.json').read_text())
            assets['host']['sha256']='0'*64
            (Path(tmp)/'bad.json').write_text(json.dumps(assets))
            f.write_text(yaml.safe_dump(dict(cfg,assets='bad.json')))
            with self.assertRaisesRegex(ValueError,'hash mismatch'):
                load(f)

    def test_caption_grid(self):
        self.assertIn('00:00:02,080',srt(CFG['captions']))
