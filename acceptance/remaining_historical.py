"""Remaining historical tests, with synthetic fixtures and original assertions."""
import sys,json,unittest
from pathlib import Path
from historical_compatibility import bind
from engine import portable as p, relational as r
from test_pattern_relations import PatternRelationTests
from test_evolution import EvolutionTests

class PatternBound(PatternRelationTests):
    def setUp(self):
        root=bind(self)
        self.path=p.DATA
        (self.path/'tracks').mkdir()
        reg=root/'source/registry'
        reg.mkdir(parents=True)
        def candidate(key,traits):
            return dict(source_id=key,label=key,provenance='SYNTHETIC_TEST_ONLY',status='HISTORICAL_NON_BINDING_CANDIDATE',characteristics=traits)
        patterns=[candidate('psy_hypnotic_loop',['rolling groove','loop driven'])]+[candidate('synthetic-'+str(i),['contrast']) for i in range(9)]
        presets=[candidate('peak_dirty_clean',['synthetic unknown trait'])]
        (reg/'r06_music_candidates.json').write_text(json.dumps(dict(system_id='666TDI-001',identity='666TDI',character_pronouns='er/ihn/ihm',patterns=patterns,presets=presets)))
        p.atomic(self.path/'tracks'/'test-track.json',{'track_id':'test-track','title':'Pressure Orbit','genre':'dark psytrance','story':'return with history','motor':'straight rolling 16th psybass 4/4','mid':'acid layer mutation','high':'spectral orbit','voice':'whisper spoken','energy':'build tension and contrast for drop','ending':'final hard stop','lyrics':'mantra return with history','avoid':'swing, pop, no static loops'})
        r.build('test-track')

class EvolutionBound(EvolutionTests):
    def setUp(self):
        bind(self)
        self.intent=dict(title='Synthetic historical test',genre='dark psytrance',bpm=148,motor='rolling',mid='acid',high='orbit',energy='pressure')
    def tearDown(self):
        pass

if __name__=='__main__':
    suite=unittest.TestSuite()
    for cls in (PatternBound,EvolutionBound):
        suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(cls))
    if suite.countTestCases()!=24: sys.exit('UNEXPECTED_TEST_COUNT')
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() and result.testsRun==24 else 1)
