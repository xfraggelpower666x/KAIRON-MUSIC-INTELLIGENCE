"""Execute original historical test methods with isolated synthetic fixtures."""
import os, sys, tempfile, json, unittest, importlib
from pathlib import Path
from unittest.mock import patch
from engine import portable as p

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'source/tests'))
from test_relational import RelationalTests
from test_heritage import HeritageTests
from test_source_adapters import TestR06

def bind(test):
    tmp=tempfile.TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    root=Path(tmp.name)
    old=(p.DATA,p.HISTORICAL)
    test.addCleanup(lambda: restore(old))
    env=patch.dict(os.environ,{'KAIRON_PRIVATE_STORAGE_ROOT':str(root)})
    env.start()
    test.addCleanup(env.stop)
    p.bind_private_storage(root)
    p.DATA.mkdir(parents=True)
    return root

def restore(old):
    p.DATA,p.HISTORICAL=old

class RelationalBound(RelationalTests):
    def setUp(self):
        bind(self)
        self.path=p.DATA
        (self.path/'tracks').mkdir()
        p.atomic(self.path/'tracks'/'test-track.json',{'track_id':'test-track','story':'awakening','motor':'straight psybass','mid':'acid','high':'spatial motion','voice':'spoken','energy':'pressure','ending':'hard stop','lyrics':'rise'})

class HeritageBound(HeritageTests):
    def setUp(self):
        bind(self)

class AdaptersBound(TestR06):
    def setUp(self):
        root=bind(self)
        reg=root/'source/registry'
        reg.mkdir(parents=True)
        records=[dict(source_id=x,zip_crc='PASS',unsafe_paths=[],repo_write_allowed=False,sha256='0'*64) for x in ['ace','synthetic-1','synthetic-2','synthetic-3','synthetic-4','synthetic-5','synthetic-6','synthetic-7']]
        (reg/'r06_intake_inventory.json').write_text(json.dumps(records))
        candidate=dict(source_id='synthetic',status='HISTORICAL_NON_BINDING_CANDIDATE',characteristics=['rolling groove'])
        (reg/'r06_music_candidates.json').write_text(json.dumps(dict(system_id='666TDI-001',identity='666TDI',character_pronouns='er/ihn/ihm',patterns=[candidate],presets=[candidate])))

if __name__=='__main__':
    suite=unittest.TestSuite()
    for cls in (RelationalBound,HeritageBound,AdaptersBound):
        suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(cls))
    count=suite.countTestCases()
    if count!=33: sys.exit('UNEXPECTED_HISTORICAL_TEST_COUNT:'+str(count))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() and result.testsRun==count else 1)
