#!/usr/bin/env python3
"""Assets100 registry tests: the ASSETS100 block in engine/props.js must hold
exactly 100 unique new prop painters, none clashing with built-in PROPS/HOLDS
names, all registered in asset_manifest (ENGINE_PROPS + lexicon reuse lists)
and listed in docs/ASSETS100.md. Offline, stdlib only."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _assets100_names():
    s = open(os.path.join(ROOT, 'engine/props.js')).read()
    block = s.split('ASSETS100 BEGIN')[1].split('ASSETS100 END')[0]
    names = []
    for line in block.splitlines():
        names += re.findall(r'\b([A-Za-z_]\w*):a(?:Food|Drink|Fruit|Plant|Animal|Home|Tool|Magic|Tech)\(', line)
    return names, s


class Assets100(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.names, cls.props_src = _assets100_names()

    def test_exactly_100_unique(self):
        self.assertEqual(len(self.names), 100)
        self.assertEqual(len(set(self.names)), 100)

    def test_markers_once(self):
        self.assertEqual(self.props_src.count('ASSETS100 BEGIN'), 1)
        self.assertEqual(self.props_src.count('ASSETS100 END'), 1)

    def test_no_clash_with_builtins(self):
        pre = self.props_src.split('ASSETS100 BEGIN')[0]
        existing = set(re.findall(r'(?m)^\s*([A-Za-z_]\w*)\s*:', pre))
        clash = sorted(set(self.names) & existing)
        self.assertEqual(clash, [], f'clashes with existing props: {clash}')

    def test_no_nested_line_arrays(self):
        # line() takes a FLAT [x1,y1,x2,y2,...] array; nested [[x,y],...]
        # silently draws nothing (canvas NaN paths) - TOOL-009.
        block = self.props_src.split('ASSETS100 BEGIN')[1].split('ASSETS100 END')[0]
        self.assertNotIn('line([[', block)

    def test_manifest_registered(self):
        m = open(os.path.join(ROOT, 'scripts/asset_manifest.py')).read()
        missing = [n for n in self.names if not re.search(r'\b%s\b' % re.escape(n), m)]
        self.assertEqual(missing, [], f'not in asset_manifest: {missing}')
        reuse = set(re.findall(r"'reuse',\s*\[\s*'(\w+)'\s*\]", m))
        self.assertTrue(set(self.names) <= reuse)

    def test_catalog_lists_all(self):
        doc = open(os.path.join(ROOT, 'docs/ASSETS100.md')).read()
        missing = [n for n in self.names if f'`{n}`' not in doc]
        self.assertEqual(missing, [], f'not in docs/ASSETS100.md: {missing}')


if __name__ == '__main__':
    unittest.main()
