"""Synthetic diagnostics; no private original data and no production writes."""
import json, tempfile, unittest, os, sys
from pathlib import Path
from unittest.mock import patch
from engine import creator_learning as c, music_memory as m, portable as p

class Isolation(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.runtime=self.root/'runtime'
        self.runtime.mkdir()
        self.history=self.root/'history'
        self.history.mkdir()
    def fixture(self, path):
        item=dict(system_id='666TDI-001', track_id='synthetic-prior', state='ISSUED', style='synthetic style', extended='synthetic extended')
        item['sha256']=m.digest(item)
        (path/'historical_music_memory.json').write_text(json.dumps(dict(schema='KAIRON_HISTORICAL_MEMORY_R20_2',system_id='666TDI-001',records=[item],feedback=[],context_notes=[])))
    def test_explicit_history(self):
        self.fixture(self.history)
        self.assertEqual(c.music_memory_audit(self.runtime,{},historical_root=self.history)['reference_count'],1)
    def test_missing_explicit_history(self):
        self.fixture(self.runtime)
        with self.assertRaisesRegex(ValueError,'HISTORICAL_SOURCE_MISSING'):
            c.music_memory_audit(self.runtime,{},historical_root=self.history)
    def test_implicit_fallback_diagnostic(self):
        self.fixture(self.runtime)
        result=c.music_memory_audit(self.runtime,{})
        print('DIAGNOSTIC_IMPLICIT_FALLBACK_REFERENCE_COUNT='+str(result['reference_count']),flush=True)
        self.assertEqual(result['reference_count'],1, 'Behavior changed: review isolation finding')
    def test_explicit_symlink_rejected(self):
        self.fixture(self.runtime)
        (self.history/'historical_music_memory.json').symlink_to(self.runtime/'historical_music_memory.json')
        with self.assertRaisesRegex(ValueError,'HISTORICAL_SYMLINK'):
            c.music_memory_audit(self.runtime,{},historical_root=self.history)

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Isolation))
    sys.exit(0 if result.wasSuccessful() and result.testsRun==4 else 1)
