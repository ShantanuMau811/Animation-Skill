#!/usr/bin/env python3
"""toolchain_test.py - offline tests for the professional toolchain modules.

No network, no model downloads, no heavy imports: ffmpeg smoke via lavfi,
Whisper conversion via the stub backend, Openverse via a saved-API fixture.
Run: python3 -m unittest tests.toolchain_test -v   (or: python3 tests/toolchain_test.py)
"""
import json, os, sys, tempfile, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts'))
import media_ffmpeg
import whisper_tools
import openverse
import earshot_tools


class TestFFmpeg(unittest.TestCase):
    @unittest.skipUnless(media_ffmpeg.find_ffmpeg(), 'ffmpeg not found')
    def test_smoke_encode_probe(self):
        with tempfile.TemporaryDirectory() as d:
            r = media_ffmpeg.smoke(d)
            self.assertGreaterEqual(r['probe']['duration'], 0.9)
            types = [s['codec_type'] for s in r['probe']['streams']]
            self.assertIn('video', types)
            self.assertTrue(os.path.exists(r['contact_sheet']))


class TestWhisperAdapter(unittest.TestCase):
    SEGMENTS = [
        {'start': 0.0, 'end': 1.2, 'text': 'hello world',
         'words': [[0.0, 0.5, 'hello'], [0.6, 1.1, 'world']]},
        {'start': 1.5, 'end': 2.6, 'text': 'this is a test',
         'words': [[1.5, 1.9, 'this'], [2.0, 2.2, 'is'], [2.3, 2.6, 'a'], [2.6, 2.6, 'test']]},
    ]

    def test_stub_conversion_with_script(self):
        v = whisper_tools.segments_to_voice(3.0, self.SEGMENTS, 'Hello world. This is a test.')
        self.assertEqual(len(v['sentences']), 2)
        self.assertEqual(v['sentences'][1][2], 'This is a test.')
        starts = [w[0] for w in v['words']]
        self.assertEqual(starts, sorted(starts))
        for a, b, _ in v['sentences']:
            self.assertLessEqual(a, b)
            self.assertTrue(0 <= a <= 3.0 and 0 <= b <= 3.0)

    def test_unavailable_is_graceful(self):
        with self.assertRaises(whisper_tools.Unavailable):
            whisper_tools.transcribe('x.wav', backend='stub', fixture=None)
        st = whisper_tools.backend_status()
        self.assertIn('faster-whisper', st)


class TestOpenverse(unittest.TestCase):
    FIXTURE = {'results': [{
        'id': 'abc-123', 'title': 'Casino night', 'creator': 'Jane Doe',
        'license': 'by', 'license_version': '4.0',
        'license_url': 'http://creativecommons.org/licenses/by/4.0/',
        'url': 'https://example.invalid/img.jpg',
        'foreign_landing_url': 'https://example.org/photos/abc-123',
        'source': 'flickr', 'width': 1920, 'height': 1080,
    }, {
        'id': 'nd-9', 'title': 'No derivatives', 'creator': 'John Roe',
        'license': 'nd', 'license_version': '4.0',
        'license_url': 'http://creativecommons.org/licenses/by-nd/4.0/',
        'url': 'https://example.invalid/never-fetched.jpg',
        'foreign_landing_url': 'https://example.org/photos/nd-9',
        'source': 'flickr',
    }]}

    def test_register_attribution_and_license_gate(self):
        items = openverse.parse_results(self.FIXTURE, 'image')
        self.assertEqual(len(items), 2)
        with tempfile.TemporaryDirectory() as d:
            made = openverse.register(items, d, download=1, allow_any=False)
            side = [m for m in made if m['id'] == 'abc-123'][0]
            meta = json.load(open(side['sidecar']))
            self.assertIn('CC BY 4.0', meta['attribution'])
            self.assertIn('https://example.org/photos/abc-123', meta['attribution'])
            self.assertEqual(meta['license_url'], 'https://creativecommons.org/licenses/by/4.0/')
            # eligible license attempted download (fails offline, recorded honestly);
            # nd-license must never be attempted:
            nd = [m for m in made if m['id'] == 'nd-9'][0]
            self.assertIsNone(nd['downloaded'])
            self.assertNotIn('download_error', nd)


class TestEarshotAdapter(unittest.TestCase):
    def test_status_shape_without_heavy_imports(self):
        st = earshot_tools.status()
        self.assertIn('available', st)
        self.assertIn('mode', st)


class TestDoctor(unittest.TestCase):
    @unittest.skipUnless(media_ffmpeg.find_ffmpeg(), 'ffmpeg not found')
    def test_core_ok(self):
        import toolchain_doctor
        r = toolchain_doctor.report(live=False)
        self.assertTrue(r['core_ok'], r)
        self.assertIn('remotion', r)


if __name__ == '__main__':
    unittest.main(verbosity=2)
