"""R26: native contextual evidence graph over existing KAIRON cards, no composer.
LYVRA 63c045fd55ada6e1511222c2eded03ff4e1079c2 is methodological provenance only.
"""
from . import motor_intelligence as motor
from .semantic_guard import occurrences

SOURCE_FIELDS=('title','story','lyrics','motor','mid','high','voice','structure','psychoacoustics','energy','atmosphere','ending')
# Functional hypotheses, not a genre assignment matrix.
CARD_FIELDS={'motor-straight':('LOW','LOWER_MID'), 'cyber-material':('UPPER_MID','HIGH'),
             'somatic-human':('UPPER_MID','HIGH'), 'psy-orbit':('UPPER_MID','HIGH'),
             'memory-return':('UPPER_MID',), 'dark-pressure':('LOW','UPPER_MID','HIGH')}

def review(intent, definitions, *, feedback=()):
    if intent.get('system_id','666TDI-001')!='666TDI-001':
        raise ValueError('FOREIGN_INTENT')
    genre=motor.front(intent.get('genre',''))
    authority=motor.field_authority(intent)
    nodes=[]
    for card in definitions:
        witnesses=[]
        for field in SOURCE_FIELDS:
            text=intent.get(field) or ''
            if not isinstance(text,str): continue
            for term in card['keywords']:
                for a,b in occurrences(text,term):
                    witnesses.append({'field':field,'span':[a,b],'text':text[a:b]})
        if not witnesses: continue
        card_id=card['id']
        outcomes=[{'id':r['id'],'rating':r['rating'],'surprise':r.get('surprise',False)}
                  for r in feedback if r.get('track_id')==intent.get('track_id')
                  and r.get('decision_id')==card_id and r.get('creator_confirmed') is True
                  and r.get('system_id')=='666TDI-001']
        linked=[]
        for layer in CARD_FIELDS.get(card_id,()):
            evidence=authority['fields'][layer]['evidence']
            if evidence:
                linked.append({'layer':layer,'evidence':evidence,'status':'REVIEW_ONLY'})
        nodes.append({'id':card_id,'origin':'KAIRON_EXISTING_CARD_REGISTRY','meaning':card['meaning'],
                      'candidate_consequence':card['consequence'],'counterrelations':list(card['anti']),
                      'witnesses':witnesses,'field_links':linked,'outcomes':outcomes,
                      'status':'REVIEW_ONLY','automatic_activation':False})
    edges=[]
    for i,left in enumerate(nodes):
        for right in nodes[i+1:]:
            shared=sorted({w['field'] for w in left['witnesses']} & {w['field'] for w in right['witnesses']})
            if shared:
                edges.append({'from':left['id'],'to':right['id'],'relation':'SHARED_SOURCE_CONTEXT',
                              'fields':shared,'status':'CAUSAL_HYPOTHESIS_REVIEW_REQUIRED'})
    # Genre is a boundary and declared context, not a keyword-driven recommendation.
    genre_links=[{'card':n['id'],'genre':g,'relation':'DECLARED_CONTEXT_ONLY',
                  'status':'REVIEW_ONLY'} for n in nodes for g in genre['anchors'][1:]
                 if genre['status']=='PASS']
    return {'system_id':'666TDI-001','revision':'R26','genre':genre,'genre_links':genre_links,
            'cards':nodes,'edges':edges,'field_authority':authority,
            'status':'HOLD' if genre['status']=='HOLD' or authority['status']=='HOLD' else 'CREATOR_REVIEW',
            'genre_rotation':False,'automatic_genre_change':False,'automatic_promotion':False,
            'audio_verified':False,'fixed_matrix':False}

def bind_output(report, fields):
    checks={k:motor.front(fields[k]['text']) for k in ('style','extended')}
    # Exact positive spans are only textual witnesses, never proof of rendering.
    witnesses=[]
    for card in report['cards']:
        for row in card['witnesses']:
            destinations=[k for k in ('style','extended','lyrics')
                          if any(occurrences(fields[k]['text'],row['text']))]
            witnesses.append({'card':card['id'],'source':row,'output_fields':destinations})
    return {'genre_front':checks,'witnesses':witnesses,
            'status':'HOLD' if report['status']=='HOLD' or any(v['status']=='HOLD' for v in checks.values()) else 'CREATOR_REVIEW',
            'automatic_rewrite':False,'audio_verified':False}
