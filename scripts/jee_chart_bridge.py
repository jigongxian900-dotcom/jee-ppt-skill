"""Retired entry point. No external modules are located or imported."""


class JeeCharts:
    """Stop old callers explicitly instead of silently changing their data schema."""

    def __init__(self, root=None):
        raise RuntimeError(
            "External chart loading has been retired. Use chart_select.py for selection, "
            "visual_evidence_contract.py for paired rows, or native_pptx.py for editable charts."
        )
