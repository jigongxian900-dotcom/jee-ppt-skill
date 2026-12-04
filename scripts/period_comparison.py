"""Validate explicitly declared comparison windows; not source authenticity."""
from datetime import date


def check_period_comparison(contract):
    errors=[]
    def fail(code,message): errors.append({'code':code,'severity':'error','message':message})
    if not isinstance(contract,dict):
        fail('invalid_period_comparison','period_comparison must be an object.');return errors
    basis=contract.get('basis')
    if basis not in ('like_for_like','target_attainment','separate_context'):
        fail('invalid_period_basis','Declare like_for_like, target_attainment or separate_context.');return errors
    windows=[]
    for name in ('current','reference'):
        w=contract.get(name)
        try:
            if not isinstance(w,dict) or w.get('coverage') not in ('full','partial'):raise ValueError()
            start=date.fromisoformat(w['start']);end=date.fromisoformat(w['end'])
            if start>end:raise ValueError()
            windows.append((start,end,(end-start).days+1))
        except (ValueError,TypeError,KeyError):
            fail('invalid_period_window',name+' requires valid ISO start/end and full/partial coverage.')
    if errors:return errors
    a,b=windows
    if basis=='like_for_like' and a[2]!=b[2]:
        fail('unequal_comparison_window','Like-for-like totals need equal day counts; MTD cannot silently compare with a full month. Declare normalized rates separately.')
    if basis=='target_attainment':
        if not (b[0]<=a[0]<=a[1]<=b[1]) or contract['reference']['coverage']!='full':
            fail('invalid_target_window','Actual dates must fall inside the declared full target period.')
    # Equal duration alone does not prove comparable stores, currency, or denominator.
    return errors
