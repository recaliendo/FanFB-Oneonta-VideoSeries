import json
import re
import unittest
from pathlib import Path

import yaml

from fanfb.prompter import make_page, read_prompt

EP = Path('episodes/2026-W15-regular-season-recap-wildcard-live')


class CameraPrompt(unittest.TestCase):
    def test_locked_cut_and_recording_hash(self):
        script = yaml.safe_load((EP / 'narration.yaml').read_text(encoding='utf-8'))
        prompt = read_prompt(EP)
        self.assertEqual(list(prompt['sections']), ['L01','L04','L09','L14','L21','L29','L36','L38','L43','L52'])
        self.assertEqual([l['id'] for l in prompt['lines']], [f'L{i:02d}' for i in range(1,61)])
        self.assertEqual([l['text'] for l in prompt['lines']], [l['text'] for l in script['lines']])
        self.assertTrue(all(set(l) == {'id', 'text', 'weight'} and l['weight'] > 0 for l in prompt['lines']))
        self.assertEqual(prompt['review'], [25, 40])
        self.assertEqual(prompt['duration'] * 25, 7147)
        self.assertIn(prompt['sha256'], Path('docs/HANDOFF_CODEX_EPISODE_02.md').read_text(encoding='utf-8'))

    def test_local_page_and_safe_serialization(self):
        page = make_page(EP)
        payload = re.search(r'<script id="data" type="application/json">(.*?)</script>', page).group(1)
        self.assertEqual(json.loads(payload), read_prompt(EP))
        self.assertIn("connect-src 'none'", page)
        self.assertIn("media-src blob:", page)
        self.assertNotRegex(page, r'https?://|\bfetch\(|\bXMLHttpRequest\b|\bsendBeacon\b')
        self.assertNotIn('<!--PROMPT_DATA-->', page)
        self.assertNotIn('private/', page)
        self.assertNotIn('JUPYTER_', page)
