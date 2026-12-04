"""Coverage metadata only. Never convert no findings into verified content."""
from time import sleep


def _summary(rows):
    if not rows or all(r['state']=='not_checked' for r in rows):
        state='not_checked'
    elif any(r['state']=='not_checked' for r in rows):
        state='partial'
    else:
        state='declared'
    return {'state':state,'items':rows,'meaning':'Declaration coverage, not a pass verdict; read audit status/findings separately.'}

def chart_coverage(deck):
    rows=[]
    flags={'denominator_known','whole_defined','components_disjoint','comparison_compatible','multiple_units','normalized'}
    for page in deck.get('pages',[]):
        for comp in page.get('components',[]):
            if comp.get('type')!='chart':continue
            contract=comp.get('spec',{}).get('semantic_contract')
            fields=sorted(flags.intersection(contract)) if isinstance(contract,dict) else []
            rows.append({'page_id':page.get('id'),'component_id':comp.get('id'),
                         'state':'declared' if fields else 'not_checked',
                         'declared_fields':fields,
                         'reason':None if fields else 'No recognized semantic assertions declared; structural checks are separate.'})
    return {'structural':{'state':'checked' if rows else 'not_checked','chart_count':len(rows)},
            'semantic':_summary(rows),
            'rendered_geometry':{'state':'not_checked','reason':'This audit does not read saved geometry or rendered pixels.'},
            'primitive_charts':'not_detected; arbitrary primitives/images are outside this chart scanner'}

def copy_coverage(deck):
    groups={k:[] for k in ('claims','evidence_refs','protected_facts','analysis')}
    for page in deck.get('pages',[]):
        c=page.get('content_contract')
        c=c if isinstance(c,dict) else {}
        claims=c.get('claims',[])
        claims=claims if isinstance(claims,list) else []
        facts=c.get('protected_facts',[])
        counts={'claims':len(claims),'protected_facts':len(facts) if isinstance(facts,list) else 0,
                'evidence_refs':sum(len(x['evidence_refs']) for x in claims if isinstance(x,dict) and isinstance(x.get('evidence_refs'),list)),
                'analysis':sum(len(x['analysis']) for x in claims if isinstance(x,dict) and isinstance(x.get('analysis'),list))}
        for k,n in counts.items():
            groups[k].append({'page_id':page.get('id'),'state':'declared' if n else 'not_checked','declared_count':n})
    return {**{k:_summary(v) for k,v in groups.items()},
            'meaning':'Counts attempted declarations including invalid ones, never successful checks. Empty/missing contracts confer no fact verification.',
            'completeness':'unknown; no inference that all required facts were declared'}

def acceptance_coverage(deck,chart_report,copy_report):
    return {'schema':'slide-master/acceptance-coverage-v1',
            'status':'not_certified',
            'chart':chart_coverage(deck),'copy':copy_coverage(deck),
            'audit_outcomes':{'chart':chart_report.get('status'),'copy':copy_report.get('status')},
            'limitations':['Legacy status/CLI behavior preserved. Use coverage with findings; pass alone does not mean checked.',
                           'No rendered review, geometry audit, factual completeness or aesthetics certification.']}





class CoverageRun:
    """Fresh report for every attempt; never leave last run's coverage at this path."""
    def __init__(self, output, source):
        import uuid
        self.path=output/'acceptance-coverage.json'
        self.data={'schema':'slide-master/acceptance-coverage-v1','status':'pending',
                   'run_id':str(uuid.uuid4()),'source_path':str(source.resolve()),
                   'source_sha256':None,'build_state':'pending','stage':'initializing',
                   'chart':{'state':'not_run'},'copy':{'state':'not_run'},
                   'audit_outcomes':{'chart':'not_run','copy':'not_run'},
                   'limitations':['Only this run is represented. Other files in a reused directory may belong to earlier failed/completed runs.',
                                  'Declaration coverage is not complete verification or certification.']}
        self.write()
    def write(self):
        import json
        from datetime import datetime,timezone
        self.data['updated_at']=datetime.now(timezone.utc).isoformat()
        temp=self.path.with_suffix('.pending.json')
        temp.write_text(json.dumps(self.data,ensure_ascii=False,indent=2),encoding='utf8')
        # Windows readers can briefly prevent replacing the destination.
        for delay in (0.02, 0.05, 0.12, 0.25):
            try:
                temp.replace(self.path)
                return
            except PermissionError as error:
                if getattr(error, 'winerror', None) not in (5, 32, 33):
                    raise
                sleep(delay)
        temp.replace(self.path)
    def stage(self, name):
        self.data['stage']=name
        self.write()
    def update(self, fields):
        self.data.update(fields)
        # The whole build is still in progress, even after audits finish.
        self.data['status']='pending'
        self.write()
    def finish(self, state, error=None):
        self.data['build_state']=state
        self.data['status']='not_certified' if state=='completed' else 'build_failed'
        if error is not None:
            self.data['failure']={'stage':self.data['stage'],'type':type(error).__name__,'message':str(error)}
        self.write()
