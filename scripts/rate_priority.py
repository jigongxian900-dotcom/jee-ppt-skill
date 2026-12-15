from pathlib import Path as P
import json
import math
from decimal import Decimal
from fractions import Fraction

def calculate(rows, target_percent):
    """Rank local reductions for an upper rate bound. Counts must be integers.

    Each input row contains a unique label, previous total, previous incidents,
    current total and current incidents. Equality meets the threshold.
    """
    if type(target_percent) not in (str,int,float,Decimal):
        raise ValueError("use a finite decimal percent")
    try:
        target = Fraction(str(target_percent))/100
    except (ValueError,ZeroDivisionError):
        raise ValueError("invalid target") from None
    if not 0 <= target <= 1 or not isinstance(rows,list) or not rows:
        raise ValueError("expected nonempty rows and a target in 0..100")
    labels=set()
    raw=[]
    def metrics(name, prior, n0, current, n1):
        gap=n1-math.floor(current*target)
        earlier=n0/prior if prior else None
        latest=n1/current if current else None
        return dict(label=name,previous_total=prior,previous_events=n0,
                    current_total=current,current_events=n1,
                    previous_rate=earlier,current_rate=latest,
                    rate_change_pp=float(100*(Fraction(n1,current)-Fraction(n0,prior))) if prior and current else None,
                    gap_pp=float(100*(Fraction(n1,current)-target)) if current else None,
                    reduction=max(gap,0),spare=max(-gap,0))
    for row in rows:
        if not isinstance(row,(tuple,list)) or len(row)!=5:
            raise ValueError("expected 5 fields")
        name,prior,n0,current,n1=row
        if not isinstance(name,str) or not name.strip() or name.strip() in labels:
            raise ValueError("labels must be unique and nonempty")
        if any(type(x) is not int or x<0 for x in row[1:]) or n0>prior or n1>current:
            raise ValueError("invalid denominator or event count")
        labels.add(name.strip())
        raw.append(metrics(name.strip(),prior,n0,current,n1))
    totals=metrics('合计',*[sum(k) for k in list(zip(*rows))[1:]])
    ranked=sorted(raw,key=lambda r:-r['reduction'])
    candidates=[r for r in ranked if r['reduction']>0]
    tied=len(candidates)>2 and candidates[1]['reduction']==candidates[2]['reduction']
    selected=candidates[:2]
    gross=sum(r['reduction'] for r in raw)
    spare=sum(r['spare'] for r in raw)
    rounding=math.floor(totals['current_total']*target)-sum(math.floor(r['current_total']*target) for r in raw)
    if totals['reduction']!=max(0,gross-spare-rounding):
        raise ArithmeticError("local vs aggregate mismatch")
    return dict(target_percent=float(target*100),totals=totals,ranked=ranked,
                positive_candidates=len(candidates),boundary_tie=tied,
                priority=[r['label'] for r in selected] if not tied else [],
                top_two_reduction=sum(r['reduction'] for r in selected),
                local_reduction=gross,local_spare=spare,rounding_allowance=rounding)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description="Reconcile local and aggregate event rate ceilings.")
    parser.add_argument('file',type=P)
    data=json.loads(parser.parse_args().file.read_text(encoding='utf-8-sig'),parse_float=Decimal)
    print(json.dumps(calculate(data['rows'],data['target_percent']),ensure_ascii=False,indent=2,allow_nan=False))
