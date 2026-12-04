# Signed contribution component (opt-in)

`contribution_component.py` complements the positive-only `growth_composition.py`: use it for signed changes on a shared unit/period/denominator, when the reading task is which groups offset or reinforce the net change. It is not a waterfall total bridge, a percent-of-net chart, an automatic page designer, or evidence of causality.

```python
from contribution_component import contribution_component
component = contribution_component(
    [{'label':'直营','value':-40}, {'label':'经销','value':-20}, {'label':'线上','value':120}],
    component_id='revenue-change', at=(60,300), size=(900,350), unit='万元')
page['components'].append(component)
# Run the existing build.py / produce.py, unchanged.
```

- Same numerical scale and zero baseline; negative labels outside negative endpoints, positive labels outside positive endpoints. All-zero data produces no nonzero bars.
- Caller supplies facts, category names and colors: positive is not automatically good, negative not automatically bad. No category regrouping such as calling direct/reseller 'offline' without evidence.
- Existing installed-font measurement reserves label room; overflow, invalid values, duplicate labels and insufficient geometry are refused instead of clipping or shrinking. 1–12 rows is a capacity limit, not an aesthetic recommendation. Very skewed data can make small bars subpixel; labels remain, not inflated widths. Labels use six significant digits (scientific notation where needed), not exact high-precision readout; original numeric values stay in metadata.
- Output uses existing primitives: editable text/shapes, source regeneration, not embedded Excel/data linkage. Defaults are optional and do not alter existing charts.
- A seven-page synthetic holdout covers mixed changes in revenue and late items, reversed signs, all-positive, all-negative, all-zero and decimal changes; real Office save/reopen/render tested. This confirms technical behavior, not a universal 95-point design capability or user acceptance.
- Test entry: `python scripts/test_contribution_component.py`. Full regression results and failures must be reported separately.

