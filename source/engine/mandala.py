"""KAIRON: advisory radial arrangement, no rendering or automatic persistence."""
def arrange(report):
    if report.get('system_id') != '666TDI-001':
        raise ValueError('FOREIGN_IDENTITY')
    if not report.get('mandala_candidate'):
        return None
    positive=report['signal_evidence']; negative=report['negated_signals']
    active={k for k,v in positive.items() if v and not negative.get(k)}
    if 'MANTRA' not in active or not active.intersection({'SPACE','DYNAMICS'}):
        return None
    roles=[('CENTER', ('MANTRA',)), ('INNER', ('MOTION','VOICE')), ('MIDDLE', ('DYNAMICS','FX')), ('OUTER', ('SPACE',))]
    # Native causal evidence is projected into functional transitions, not new rules.
    causal=report.get('causal_evidence', {})
    transitions=[]
    for item in causal.get('candidates', []):
        functions=item.get('functions', [])
        if not functions or not item.get('evidence'):
            continue
        transitions.append({'id':item['id'], 'functions':list(functions),
                            'relation':item.get('relation'), 'effect':item.get('effect'),
                            'counterfactual':item.get('counterfactual'),
                            'status':'CREATOR_REVIEW_REQUIRED'})
    # Dynamische Kanten: nur tatsächlich aktive Funktionen verbinden.
    ring_by_function={key:name for name,keys in roles for key in keys if key in active}
    edges=[]
    for rel in report.get('functional_relations', []):
        left,right=rel.get('from'),rel.get('to')
        if left in active and right in active:
            edges.append({'from':left,'to':right,'from_ring':ring_by_function[left],
                          'to_ring':ring_by_function[right],'relation':rel['relation'],
                          'effect':rel.get('impact'),'status':'REVIEW_ONLY'})
    occupied=[name for name,keys in roles if active.intersection(keys)]
    return {'dynamic_rings':occupied,'functional_edges':edges,
            'transformation_options':transitions,
            'causal_transitions':transitions,
            'counterevidence':causal.get('counterevidence', []),
            'status':'REVIEW_ONLY','rings':[{'ring':name,'functions':[k for k in keys if k in active]} for name,keys in roles], 'gates':['BUILD','BREAK','RETURN'] if 'DYNAMICS' in active else [], 'low_stable':None,'low_stability_required':True,'low_stability_status':'UNMEASURED_REQUIRES_REVIEW','audio_measured':False,'automatic_promotion':False}
