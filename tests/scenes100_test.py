#!/usr/bin/env python3
"""Scenes100 registry tests: the SCENES100 blocks must hold exactly 100 new
assets (56 world.js sets + 28 world.js rooms + 16 props.js vehicles), with no
name clashes against the pre-existing SETS / ROOMS / PROPS, all registered in
asset_manifest (ENGINE_PROPS + lexicon reuse lists) and listed in
docs/SCENES100.md. Offline, stdlib only."""
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))


def _block(src, kind):
    return src.split(f'SCENES100 BEGIN ({kind})')[1].split(f'SCENES100 END ({kind})')[0]


def _scenes100():
    w = open(os.path.join(ROOT, 'engine/world.js')).read()
    p = open(os.path.join(ROOT, 'engine/props.js')).read()
    sets = re.findall(r'(?m)^(\w+)\(K,o\)\{', _block(w, 'sets'))
    rooms = re.findall(r'(?m)^(\w+):\{wall:', _block(w, 'rooms'))
    veh = _block(p, 'vehicles')
    vehicles = re.findall(r'(?m)^ (\w+):', veh.split('Object.assign(PROPS,{')[1])
    return sets, rooms, vehicles, w, p


class Scenes100(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sets, cls.rooms, cls.vehicles, cls.wsrc, cls.psrc = _scenes100()
        cls.all = cls.sets + cls.rooms + cls.vehicles

    def test_exactly_100_unique(self):
        self.assertEqual(len(self.sets), 56)
        self.assertEqual(len(self.rooms), 28)
        self.assertEqual(len(self.vehicles), 16)
        self.assertEqual(len(self.all), 100)
        self.assertEqual(len(set(self.all)), 100)

    def test_markers_once(self):
        for kind in ('sets', 'rooms'):
            self.assertEqual(self.wsrc.count(f'SCENES100 BEGIN ({kind})'), 1)
            self.assertEqual(self.wsrc.count(f'SCENES100 END ({kind})'), 1)
        self.assertEqual(self.psrc.count('SCENES100 BEGIN (vehicles)'), 1)
        self.assertEqual(self.psrc.count('SCENES100 END (vehicles)'), 1)

    def test_no_clash_with_builtins(self):
        wpre = self.wsrc.split('// ===== SCENES100 BEGIN (sets) =====')[0]
        pre_sets = set(re.findall(r'(?m)^ (\w+)[(,]', wpre.split('export const SETS={')[1]))
        rpre = self.wsrc.split('// ===== SCENES100 BEGIN (rooms) =====')[0]
        pre_rooms = set(re.findall(r'(?m)^ (\w+):', rpre.split('const ROOMS={')[1]))
        ppre = self.psrc.split('// ===== SCENES100 BEGIN (vehicles) =====')[0]
        pre_props = set(re.findall(r'(?m)^ (\w+)[:\(]', ppre.split('export const PROPS={')[1].split('PROPS.item=')[0]))
        self.assertEqual(sorted(set(self.sets) & pre_sets), [])
        self.assertEqual(sorted(set(self.rooms) & pre_rooms), [])
        self.assertEqual(sorted(set(self.vehicles) & pre_props), [])
        # also no clash of set/room names with existing prop names sharing the manifest namespace is
        # allowed by the engine, but keep the 100 globally unique (checked above).

    def test_referenced_props_exist(self):
        # Every prop name placed by the SCENES100 sets/rooms must be a real
        # PROPS painter (bag/ball/flower/mic/torch are HOLDS-only hand items
        # and throw 'unknown prop' in play.js - caught here, TOOL-010).
        def prop_keys(src):
            keys = set()
            for m in re.finditer(r'(?:export const PROPS=\{|Object\.assign\(PROPS,\{)', src):
                i = m.end() - 1  # at '{'
                depth = 0
                j = i
                while j < len(src):
                    ch = src[j]
                    if ch == '{':
                        depth += 1
                    elif ch == '}':
                        depth -= 1
                        if depth == 0:
                            break
                    elif depth == 1 and (src[j - 1] in '{,' or src[j - 1] in ' \t\n'):
                        km = re.match(r'([A-Za-z_]\w*)\s*:', src[j:])
                        if km:
                            keys.add(km.group(1))
                    j += 1
            return keys
        keys = prop_keys(self.psrc)
        blocks = _block(self.wsrc, 'sets') + _block(self.wsrc, 'rooms')
        refs = set(re.findall(r"\['(\w+)',", blocks))
        img_names = {'checker', 'cot_front', 'cot_q', 'pink', 'pine', 'tree_big', 'tree_can',
                     'tree_mid', 'bush', 'flowers', 'wild', 'range', 'shed', 'well'}
        missing = sorted((refs - img_names) - keys)
        self.assertEqual(missing, [], f'props referenced by SCENES100 but not in PROPS: {missing}')

    def test_no_nested_line_arrays(self):
        # line() takes a FLAT [x1,y1,x2,y2,...] array; nested [[x,y],...]
        # silently draws nothing (canvas NaN paths) - TOOL-009.
        self.assertNotIn('line([[', _block(self.psrc, 'vehicles'))

    def test_manifest_registered(self):
        import asset_manifest as am
        missing = [n for n in self.all if n not in am.ENGINE_PROPS]
        self.assertEqual(missing, [], f'not in ENGINE_PROPS: {missing}')
        reuse = set()
        for _rx, _label, method, details in am.LEXICON:
            if method == 'reuse':
                reuse.update(details)
        self.assertTrue(set(self.all) <= reuse)

    def test_catalog_lists_all(self):
        doc = open(os.path.join(ROOT, 'docs/SCENES100.md')).read()
        missing = [n for n in self.all if f'`{n}`' not in doc]
        self.assertEqual(missing, [], f'not in docs/SCENES100.md: {missing}')


if __name__ == '__main__':
    unittest.main()
