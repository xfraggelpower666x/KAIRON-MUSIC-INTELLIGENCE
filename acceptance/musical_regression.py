"""Synthetic acceptance of existing musical modules; no private data or guard bypass."""
import os, sys, tempfile, json, unittest
from pathlib import Path
from engine import portable as p, relational as r, heritage as h, evolution as e, source_adapters as a
class SyntheticMusical(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.old = p.DATA, p.HISTORICAL
        self.addCleanup(self.restore)
        self.private = root / 'private'
        self.private.mkdir()
        self.oldenv = os.environ.get('KAIRON_PRIVATE_STORAGE_ROOT')
        os.environ['KAIRON_PRIVATE_STORAGE_ROOT'] = str(self.private)
        p.bind_private_storage(self.private)
        self.track = p.create_track(dict(title='Synthetic acceptance', genre='dark psytrance', bpm=148, motor='straight rolling bass', mid='acid', high='spatial motion', energy='pressure contrast', story='test narrative', ending='hard stop', voice='spoken'))
    def restore(self):
        p.DATA, p.HISTORICAL = self.old
        if self.oldenv is None:
            os.environ.pop('KAIRON_PRIVATE_STORAGE_ROOT', None)
        else:
            os.environ['KAIRON_PRIVATE_STORAGE_ROOT'] = self.oldenv
    def test_graph(self):
        self.assertGreaterEqual(r.build(self.track['track_id'])['node_count'], 7)
        self.assertTrue(r.verify(r.read(self.track['track_id'])))
    def test_graph_idempotent(self):
        t = self.track['track_id']
        self.assertEqual(r.build(t)['revision'], r.build(t)['revision'])
    def test_event_chain(self):
        self.assertEqual(p.rehydrate()['status'], 'VERIFIZIERT_LOCAL')
    def test_audio_not_claimed(self):
        self.assertFalse(r.build(self.track['track_id'])['audio_verified'])
    def test_pressure(self):
        self.assertEqual(e.pressure_arc()['status'], 'STRUCTURAL_MODEL_OK')
        self.assertEqual(e.pressure_arc(['BODY_LOCK','LOAD','IMPACT_RETURN'])['status'], 'PARTIAL')
    def test_tension(self):
        self.assertEqual(e.predictive_tension([{'type':'EXPECT','anchor':'a'}])['status'], 'PARTIAL')
    def test_heritage(self):
        self.assertIsNone(h.style_context('bunker spoken psytechno')['bpm'])
        self.assertFalse(h.role_boundary('MUSIC_AUTHORING')['automatic_cross_mode_activation'])
    def test_utf16(self):
        self.assertEqual(a.character_count('🧠','utf16_units'),2)
    def test_synthetic_catalog(self):
        f = self.private / 'source/registry/r06_music_candidates.json'
        f.parent.mkdir(parents=True,exist_ok=True)
        f.write_text(json.dumps(dict(system_id='666TDI-001',identity='666TDI',character_pronouns='er/ihn/ihm',patterns=[],presets=[])))
        self.assertEqual(a.match_patterns('unrelated'),[])
    def test_historical_identity_not_native_host(self):
        self.assertEqual(e.identity()['system_id'],'666TDI-001')
        self.assertFalse(h.role_boundary('MUSIC_AUTHORING')['foreign_trigger_activation'])
if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SyntheticMusical)
    if suite.countTestCases()!=10: sys.exit('INCOMPLETE_TEST_SUITE')
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() and result.testsRun==10 else 1)
