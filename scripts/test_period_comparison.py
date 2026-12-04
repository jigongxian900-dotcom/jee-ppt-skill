import unittest
from period_comparison import check_period_comparison as check
def win(a,b,c='partial'):return dict(start=a,end=b,coverage=c)
class PeriodTests(unittest.TestCase):
    def test_aligned_yoy(self):
        self.assertEqual(check(dict(basis='like_for_like',current=win('2026-10-01','2026-10-26'),reference=win('2025-10-01','2025-10-26'))),[])
    def test_mtd_full_month_refused(self):
        self.assertEqual(check(dict(basis='like_for_like',current=win('2026-10-01','2026-10-26'),reference=win('2026-09-01','2026-09-30','full')))[0]['code'],'unequal_comparison_window')
    def test_chart_quality_integration(self):
        from chart_quality import semantic_checks
        contract=dict(basis='like_for_like',current=win('2026-10-01','2026-10-26'),reference=win('2026-09-01','2026-09-30','full'))
        issues,_=semantic_checks({'kind':'bar','semantic_contract':{'period_comparison':contract}})
        self.assertTrue(any(i['code']=='unequal_comparison_window' for i in issues))
    def test_reversed_and_missing_coverage(self):
        for c in (win('2026-10-26','2026-10-01'),{'start':'2026-10-01','end':'2026-10-26'}):
            self.assertTrue(check(dict(basis='like_for_like',current=c,reference=win('2025-10-01','2025-10-26'))))
    def test_legacy_untouched(self):
        from chart_quality import semantic_checks
        self.assertEqual(semantic_checks({'kind':'bar'}),([],[]))
    def test_target(self):
        self.assertEqual(check(dict(basis='target_attainment',current=win('2026-10-01','2026-10-26'),reference=win('2026-10-01','2026-10-31','full'))),[])
    def test_target_wrong_month(self):
        self.assertTrue(check(dict(basis='target_attainment',current=win('2026-10-01','2026-10-26'),reference=win('2026-09-01','2026-09-30','full'))))
    def test_invalid(self):
        for c in (None,{},dict(basis='like_for_like',current=win('2026-10-32','2026-10-26'),reference=win('2025-10-01','2025-10-26'))):self.assertTrue(check(c))
    def test_context_is_not_claimed_comparable(self):
        self.assertEqual(check(dict(basis='separate_context',current=win('2026-10-01','2026-10-26'),reference=win('2026-09-01','2026-09-30','full'))),[])
if __name__=='__main__':unittest.main()


