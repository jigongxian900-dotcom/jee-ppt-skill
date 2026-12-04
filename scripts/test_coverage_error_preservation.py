import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from build import build
class PreserveErrorTests(unittest.TestCase):
 def test_report_failure_does_not_mask_original(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);src=p/'x.json';src.write_text('{bad')
   with patch('audit_coverage.CoverageRun.finish',side_effect=OSError('disk full')):
    with self.assertRaises(ValueError) as ctx:build(src,p/'out')
   self.assertIn('Coverage failure report',str(ctx.exception.__notes__))
if __name__=='__main__':unittest.main()
