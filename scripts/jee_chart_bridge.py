"""Read validated chart geometry from the installed Jee Charts source."""

from importlib import import_module
from pathlib import Path
import sys


class JeeCharts:
    def __init__(self, root=None):
        root = Path(root) if root is not None else Path(__file__).resolve().parents[2]/"jee-charts-master"
        self.scripts = (root/"scripts").resolve()
        for name in ("chart_html", "chart_geometry"):
            if not (self.scripts/f"{name}.py").is_file():
                raise FileNotFoundError(f"Jee Charts script is missing: {self.scripts/name}.py")
        self.chart_html = self._load("chart_html")
        self.geometry = self._load("chart_geometry")

    def _load(self, name):
        sys.path.insert(0, str(self.scripts))
        try:
            module = import_module(name)
        finally:
            sys.path.pop(0)
        if Path(module.__file__).resolve().parent != self.scripts:
            raise ValueError(f"{name} was loaded from a different Jee Charts installation")
        return module

    def validate(self, charts):
        return self.chart_html.validate({"title": "Jee PPT evidence", "charts": charts})

    def marks(self, chart):
        """Return the real SVG geometry and the numeric ledger used to build it."""
        self.validate([chart])
        return self.chart_html.svg_chart(chart)
