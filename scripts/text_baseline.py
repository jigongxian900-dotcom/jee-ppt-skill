"""Opt-in single-line baseline contract; never infer intent from lack of newlines."""
def is_single_line(o):
    value=o.get('single_line',False)
    if not isinstance(value,bool):
        raise ValueError('single_line must be boolean')
    if value and any(c in str(o.get('text','')) for c in ('\n','\r','\v','\u2028','\u2029')):
        raise ValueError('single_line text must not contain line breaks')
    return value

def effective_line_height(o):
    single=is_single_line(o)
    # Explicit user spacing always wins, including on single-line labels.
    return float(o['line_height']) if 'line_height' in o else (1.0 if single else 1.4)
