import re, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RUNTIME=[ROOT/'SKILL.md',*list((ROOT/'rules').rglob('*')),*list((ROOT/'references').rglob('*')),*list((ROOT/'schemas').rglob('*')),*list((ROOT/'examples').rglob('*')),*list((ROOT/'scripts').rglob('*'))]
RUNTIME=[p for p in RUNTIME if p.is_file() and p.name not in ('source-register.md','test_runtime_independence.py')]
BANNED=[r'\.\./\.\./ppt-master/SKILL\.md',r'\.\./\.\./slide-maker/SKILL\.md',r'\.\./\.\./qifei-proposal-v2/SKILL\.md',r'\.\./\.\./huashu-design/SKILL\.md',r'\.\./\.\./frontend-slides/SKILL\.md',r'\.\./\.\./codex-ppt/SKILL\.md',r'open-pptd-chart-pipeline/scripts',r'resolve_pptd_cli',r'check_chart_runtime',r'chart_palettes',r'import_module\(',r'sys\.path\.insert']
OPTIONAL_DYNAMIC_LOADERS = {
    "references/styles/oil-slide-upstream/scripts/verify_deck.py": {r'sys\.path\.insert'},
    "scripts/jee_chart_bridge.py": {r'import_module\(', r'sys\.path\.insert'},
}
class RuntimeIndependence(unittest.TestCase):
    def test_no_external_skill_or_archived_engine_runtime_routes(self):
        hits=[]
        for p in RUNTIME:
            try:t=p.read_text(encoding='utf-8-sig')
            except Exception:continue
            allowed = OPTIONAL_DYNAMIC_LOADERS.get(p.relative_to(ROOT).as_posix(), set())
            for pat in BANNED:
                if pat not in allowed and re.search(pat,t,re.I):hits.append(f'{p.relative_to(ROOT)} matches {pat}')
        self.assertEqual(hits,[],'External PPT Skill/runtime dependency found:\n'+'\n'.join(hits))
    def test_core_builders_do_not_import_optional_bridges(self):
        for name in ('build.py', 'engine.py', 'native_pptx.py', 'produce.py'):
            self.assertNotRegex((ROOT / 'scripts' / name).read_text(encoding='utf-8-sig'),
                                r'\b(?:jee_chart_bridge|rebuild_with_slidemuse)\b')
    def test_internal_native_writer_exists(self):
        self.assertTrue((ROOT/'scripts'/'native_pptx.py').is_file())
        self.assertTrue((ROOT/'scripts'/'engine.py').is_file())
        self.assertTrue((ROOT/'scripts'/'build.py').is_file())
if __name__=='__main__':unittest.main(verbosity=2)

