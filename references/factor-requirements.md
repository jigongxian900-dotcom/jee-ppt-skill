# Ordered factor bridge and remaining-target requirements

`factor_requirements.py` adds two reusable calculations and uses no external PPT skill. Results feed existing chart components; it is not a new layout/template engine.

```python
from factor_requirements import factor_bridge, remaining_requirement
bridge = factor_bridge(50542, old_daily_revenue, 43669, new_daily_revenue,
    order='a_then_b', labels=('营业店日变化','日店均变化'), scale=10000)
# Pass start/end/changes to the existing waterfall chart compiler.
requirement = remaining_requirement(actual_order, monthly_target,
    cutoff='2026-10-26', period_end='2026-10-31')
```

- Order must be explicit. A-then-B means `(A1-A0)*B0`, then `A1*(B1-B0)`; B-then-A produces different factor amounts with the same reconciled total. No causal attribution or unique attribution claim.
- Inputs are finite nonnegative factors, and caller must verify compatible period/unit/denominator. It cannot infer whether store-days or store count is the appropriate factor.
- Remaining-day requirement assumes the cutoff day is completed and counts later complete calendar days. Gap/remaining days is a requirement, not forecast, feasibility or authorized action. At period end with an unmet target, per-day result is null, not infinity; achieved targets return zero remaining requirement.
- Tests cover growth/decline/zero factors, both orderings, invalid input and closed/overachieved periods. Actual Indonesia case compares against existing same-topic external-skill pages; it closes identified analytical gaps but does not demonstrate mainstream quality leadership.
