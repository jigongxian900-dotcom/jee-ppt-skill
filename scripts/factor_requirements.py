"""Explicit two-factor accounting and remaining-target requirements, not causes/forecasts."""
from decimal import Decimal
from datetime import date
import math

def number(v):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0:
        raise ValueError('Finite nonnegative input required.')
    return Decimal(str(v))

def factor_bridge(x0,y0,x1,y1,*,order,labels=('Factor A','Factor B'),scale=1):
    a,b,c,d=map(number,(x0,y0,x1,y1));s=number(scale)
    if not s or order not in ('a_then_b','b_then_a') or len(labels)!=2:
        raise ValueError('Positive scale, two labels and explicit valid order required.')
    if order=='a_then_b':effects=[(labels[0],(c-a)*b),(labels[1],c*(d-b))]
    else:effects=[(labels[1],a*(d-b)),(labels[0],(c-a)*d)]
    def out(v):
        f=float(v/s)
        if not math.isfinite(f):raise ValueError('Output overflows; rescale explicitly.')
        return f
    return {'start':out(a*b),'end':out(c*d),'changes':[{'name':n,'value':out(v)} for n,v in effects],
            'order':order,'interpretation':'ordered accounting identity, not causal attribution; effects depend on order'}

def remaining_requirement(actual,target,*,cutoff,period_end):
    a,t=map(number,(actual,target));start=date.fromisoformat(cutoff);end=date.fromisoformat(period_end)
    if end<start:raise ValueError('Cutoff cannot be later than target period end.')
    days=(end-start).days;gap=max(Decimal(0),t-a)
    return {'remaining_complete_days':days,'gap':float(gap),
            'required_per_day':float(gap/days) if days else (0.0 if gap==0 else None),
            'status':'period_ended_unmet' if not days and gap else 'requirement_only',
            'interpretation':'required average over days after the stated completed cutoff; not a forecast'}
