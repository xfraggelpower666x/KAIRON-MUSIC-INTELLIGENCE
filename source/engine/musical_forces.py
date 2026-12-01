"""R19.9: additive track-local musical relationship review, not a composer."""
from . import semantic_intelligence as semantic, creative_causal as causal
from .semantic_guard import occurrences

TERMS = {
 'wild': ('directed chaos','wild accents','mutating timbres','wild percussion'),
 'direction': ('shared motif','rhythmic anchor','narrative direction'),
 'oddity': ('unusual accent','unexpected handoff','percussion melody'),
 'currentCause': ('answers vocal rhythm','supports current motif','answers acid'),
 'dissonance': ('artistic dissonance','intentional dissonance'),
 'damage': ('digital clipping','technical damage','unwanted crackle'),
 'genreDrift': ('unrequested genre drift',),
 'lowDamage': ('unstable sub','smeared kick','uncontrolled tempo drift'),
 'unverifiedClaim': ('guaranteed rear localization',),
 'themeLeak': ('prior story copied without approval',),
 'guardFail': ('missing required genre root','missing mastering guard'),
 'microEvent': ('micro events','micro-events','micro variations','rhythmic micro accents','microereignisse'),
 'pressure': ('physical pressure','sub pressure','perceived pressure','körperlicher druck','subdruck'),
 'distance': ('near far contrast','near-far contrast','foreground background contrast','nähe distanz'),
 'redistribution': ('energy redistribution','redistribute energy','layer exchange','energie umverteilen'),
 'coPlayer': ('acid answers voice','voice answers acid','silence answers motif','guitar answers voice','percussion answers motif'),
 'emotion': ('grief','hope','defiance','longing','emotional release','trauer','hoffnung','sehnsucht'),
 'dialogue': ('call and response','answers vocal rhythm','answers acid','instrumental handoff','antwortet auf acid','antwortet auf den gesang'),
}
FIELDS = ('story','motor','mid','high','voice','structure','psychoacoustics','energy','atmosphere','ending')

def reference_review(flags):
    if any(flags.get(k) is True for k in ('genreDrift','damage','lowDamage','unverifiedClaim','themeLeak','guardFail')):
        return 'HOLD'
    if ((flags.get('wild') is True and flags.get('direction') is True) or
        (flags.get('oddity') is True and flags.get('currentCause') is True) or flags.get('dissonance') is True or
        (flags.get('perceptual') is True and flags.get('lowStable') is True)):
        return 'CANDIDATE'
    return 'REVIEW'

def derive(intent, sem, ca):
    if not isinstance(intent,dict) or intent.get('system_id','666TDI-001') != '666TDI-001':
        raise ValueError('INVALID_OR_FOREIGN_INTENT')
    if any(r.get("system_id") != "666TDI-001" for r in (sem, ca)):
        raise ValueError("FOREIGN_ANALYSIS_NOT_ALLOWED")
    evidence={}
    for key,terms in TERMS.items():
        rows=[]
        for field in FIELDS:
            value=intent.get(field)
            if not isinstance(value,str): continue
            for term in terms:
                for a,b in occurrences(value,term):
                    rows.append({'field':field,'span':[a,b],'text':value[a:b]})
        if rows: evidence[key]=rows
    # Positive uncontradicted functions only. Titles and sung lyrics do not establish physical motor facts.
    active={}
    for f in sem['functions']:
        if f['status']=='SUPPORTED':
            rows=[e for e in f['support_evidence'] if e['field'] in FIELDS]
            if rows: active[f['id']]=rows
    flags={k:True for k in evidence}
    for key,fn in [('lowStable','LOW_ANCHOR'),('perceptual','SPATIAL_MOTION')]:
        if fn in active: flags[key]=True; evidence[key]=active[fn]
    if 'FORWARD_MOTION' in active and 'direction' not in flags:
        flags['direction']=True; evidence['direction']=active['FORWARD_MOTION']
    possibilities=[]
    status=reference_review(flags)
    relations={r['id']:r for r in ca.get('emergences',[]) if r.get('status')=='CREATIVE_EMERGENCE_CANDIDATE' and all(f in active for f in r['functions'])}
    def propose(name,keys,reason,relation=None):
        if all(k in evidence for k in keys) and (relation is None or relation in relations):
            possibilities.append({'id':name,'evidence':{k:evidence[k] for k in keys},'reason':reason,'causal_relation':relations.get(relation),'status':'HOLD' if status=='HOLD' else 'CANDIDATE','creator_review_required':True})
    propose('DIRECTED_CHAOS',('wild','direction'),'Preserve asymmetry while maintaining the declared trajectory.')
    propose('SPECTRAL_MOTION',('perceptual','lowStable'),'Keep the low reference stable while upper layers move.','STABLE_CORE_MOVING_FIELD')
    propose('INSTRUMENTAL_CONVERSATION',('dialogue',),'Review the explicit response relationship; do not prescribe instruments.')
    for relation in ('VOICE_AS_NARRATIVE_ANCHOR','EXPECTATION_PAYOFF','TRANSFORMING_RECURRENCE'):
        if relation in relations:
            propose('EMOTIONAL_RESONANCE',('emotion',),'Connect declared emotion to the evidenced musical relation; no inferred listener reaction.',relation)
    # Emotional and response candidates are reviewable even without wildness.
    if status=='REVIEW' and possibilities:
        status='CANDIDATE'
    # R21.3: gemeinsame funktionale Kanten statt zusätzlicher Genre-Schablonen.
    edges=[]
    for left,right,kind in [('wild','direction','CHAOS_TRAJECTORY'),
                            ('perceptual','lowStable','SPATIAL_ANCHOR'),
                            ('emotion','perceptual','EMOTIONAL_SPACE'),
                            ('emotion','direction','EMOTIONAL_TRAJECTORY')]:
        if left in evidence and right in evidence:
            edges.append({'from':left,'to':right,'relation':kind,
                          'evidence':{left:evidence[left],right:evidence[right]},
                          'status':'HOLD' if status=='HOLD' else 'CREATOR_REVIEW_REQUIRED',
                          'audio_measured':False})
    if 'DYNAMIC_CONTRAST' in active and 'perceptual' in evidence:
        edges.append({'from':'DYNAMIC_CONTRAST','to':'perceptual',
                      'relation':'CONTRAST_SPATIAL_MOVEMENT',
                      'evidence':{'DYNAMIC_CONTRAST':active['DYNAMIC_CONTRAST'],'perceptual':evidence['perceptual']},
                      'status':'HOLD' if status=='HOLD' else 'CREATOR_REVIEW_REQUIRED','audio_measured':False})
    # R24: connect supported functions without imposing a fixed sequence.
    for left,right,kind in [('microEvent','direction','MICRO_EVENT_TRAJECTORY'),
                            ('pressure','lowStable','PRESSURE_ANCHOR'),
                            ('distance','emotion','EMOTIONAL_DISTANCE'),
                            ('pressure','perceptual','PRESSURE_SPATIAL_CONTRAST')]:
        if left in evidence and right in evidence:
            edges.append({'from':left,'to':right,'relation':kind,
                          'evidence':{left:evidence[left],right:evidence[right]},
                          'status':'HOLD' if status=='HOLD' else 'CREATOR_REVIEW_REQUIRED',
                          'audio_measured':False})
    chains=[]
    for first in edges:
        for second in edges:
            if first['to']==second['from'] and first['from']!=second['to']:
                chains.append({'path':[first['from'],first['to'],second['to']],
                               'relations':[first['relation'],second['relation']],
                               'status':'HOLD' if status=='HOLD' else 'REVIEW_ONLY',
                               'evidence':[first['evidence'],second['evidence']]})
    from .motor_intelligence import field_authority
    authority=field_authority(intent)
    if authority['status']=='HOLD':
        status='HOLD'
        for item in possibilities+edges+chains: item['status']='HOLD'
    # Candidate relations preserve source evidence; they never assign a fixed sound.
    interactions=[]
    for key,role in [('redistribution','PRESSURE_WITHOUT_GLOBAL_GAIN'),('coPlayer','CONTEXTUAL_SOUND_ACTOR')]:
        if key in evidence:
            interactions.append({'relation':role,'evidence':evidence[key],
                                 'status':'HOLD' if status=='HOLD' else 'CREATOR_REVIEW_REQUIRED'})
    return {'field_authority':authority,'field_interactions':interactions,'functional_chains':chains,'functional_edges':edges,'system_id':'666TDI-001','revision':'R19.9','status':status,'evidence':evidence,'possibilities':possibilities,'flags':flags,'audio_verified':False,'automatic_promotion':False,'mandatory_sequence':False,'read_only':True}


def assess(intent, total_bars=None):
    """Convenience entry; the existing preanalysis remains the consumer."""
    from . import track_preanalysis
    sem=semantic.assess(intent)
    ca=causal.assess(intent)
    pre=track_preanalysis.assess(intent,sem,ca,total_bars)
    return {**pre['musical_forces'],'semantic':sem,'causal':ca,'preanalysis':pre}
