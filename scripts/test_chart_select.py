"""Semantic counterexamples: do not confuse breadth of vocabulary with rendered support."""
import json
import unittest
from chart_select import BASE, select, validate

class ChartSelectionTests(unittest.TestCase):
 def chosen(self,**kw): return select(kw)['selected']
 def test_nine_families(self):
  d=json.loads((BASE/'assets/visual-vocabulary.json').read_text(encoding='utf-8'))
  self.assertEqual(len(d['families']),9)
  self.assertEqual(len({f['id'] for f in d['families']}),9)
 def test_rank_level_not_rank_change(self):
  self.assertEqual(self.chosen(task='rank_level'),'ordered_bar')
 def test_rank_change_tracks_identity(self):
  for periods,want in [(2,'slope'),(12,'bump')]:
   with self.subTest(periods=periods):
    self.assertEqual(self.chosen(task='rank_change',period_count=periods,same_entities=True),want)
  self.assertEqual(self.chosen(task='rank_change',period_count=12),'ordered_bar')
 def test_multiple_units_not_default_dual_axis(self):
  self.assertEqual(self.chosen(task='time_trend',period_count=12,multiple_units=True),'small_multiples')
 def test_single_period_not_trend(self):
  self.assertEqual(self.chosen(task='time_trend',period_count=1),'summary_table')
 def test_irregular_dates_warning(self):
  r=select({'task':'time_trend','period_count':6,'irregular_time':True})
  self.assertTrue(r['warnings']);self.assertEqual(r['selected'],'line')
 def test_two_period_not_long_trend(self):
  self.assertEqual(self.chosen(task='two_period_change',period_count=2,same_entities=True),'dumbbell')
 def test_distribution_means_never_invent_density(self):
  for kind in ['none','mean_only']:
   with self.subTest(kind=kind):
    r=select({'task':'distribution','sample_kind':kind})
    self.assertEqual(r['selected'],'summary_table')
    self.assertIn('violin',[x['chart'] for x in r['rejected']])
 def test_distribution_summary_and_raw_differ(self):
  self.assertEqual(self.chosen(task='distribution',sample_kind='quantiles'),'boxplot')
  self.assertEqual(self.chosen(task='distribution',sample_kind='raw'),'histogram')
 def test_funnel_requires_both_cohort_and_nesting(self):
  for cohort,nested,expected in [(True,True,'funnel'),(True,False,'stage_counts'),(False,True,'stage_counts'),(None,None,'stage_counts')]:
   with self.subTest(cohort=cohort,nested=nested):
    self.assertEqual(self.chosen(task='conversion',same_cohort=cohort,nested_stages=nested),expected)
 def test_flow_requires_observed_links(self):
  self.assertEqual(self.chosen(task='flow',links_observed=False),'stage_counts')
  self.assertEqual(self.chosen(task='flow',links_observed=True),'sankey')
 def test_waterfall_requires_reconcilable_addition(self):
  self.assertEqual(self.chosen(task='contribution',additive_parts=True),'waterfall')
  self.assertEqual(self.chosen(task='contribution',additive_parts=False),'driver_comparison')
 def test_counts_and_rates_choose_different_maps(self):
  self.assertEqual(self.chosen(task='spatial',geography_matters=True,metric_kind='count'),'proportional_symbol_map')
  r=select({'task':'spatial','geography_matters':True,'metric_kind':'rate','denominator_known':True})
  self.assertEqual(r['selected'],'choropleth')
  self.assertEqual(r['recommendations'][0]['implementation']['state'],'custom_design_required')
 def test_location_labels_do_not_force_map(self):
  self.assertEqual(self.chosen(task='spatial',metric_kind='count'),'ordered_bar')
 def test_overlapping_parts_never_pie(self):
  self.assertEqual(self.chosen(task='part_to_whole',whole_defined=True,components_disjoint=False),'ordered_bar')
 def test_target_direction(self):
  self.assertEqual(self.chosen(task='target',actual=8,target=10,direction='lower'),'bullet')
  self.assertEqual(self.chosen(task='target',actual=120,target=100,direction='higher'),'progress')
  self.assertEqual(self.chosen(task='target',actual=2,target=0,direction='higher'),'bullet')
 def test_forecast_bands_need_intervals(self):
  self.assertEqual(self.chosen(task='time_trend',period_count=12,forecast=True),'line')
  self.assertEqual(self.chosen(task='time_trend',period_count=12,forecast=True,intervals_available=True),'fan')
 def test_correlation_needs_pairs(self):
  self.assertEqual(self.chosen(task='relationship'),'summary_table')
  self.assertEqual(self.chosen(task='relationship',paired_observations=True),'scatter')
 def test_unknown_task_not_fake_fallback(self):
  r=select({'task':'bespoke_process_capacity'})
  self.assertEqual(r['status'],'needs_design_judgment');self.assertIsNone(r['selected'])
 def test_unvalidated_registration_not_production_proof(self):
  r=select({'task':'rank_level'})['recommendations'][0]['implementation']
  self.assertEqual(r['render_check'],'not_run');self.assertEqual(r['data_edit_check'],'not_run')
 def test_request_mismatch_not_silent(self):
  self.assertTrue(select({'task':'rank_level','requested_chart':'doughnut'})['warnings'])
 def test_bad_types_and_unknown_fields_fail(self):
  bad=[{'task':'flow','links_observed':'false'},{'task':'time_trend','period_count':True},{'task':'target','actual':float('nan')},{'task':'distribution','sample_kind':'guessed'},{'task':'rank_level','typo':5}]
  for x in bad:
   with self.subTest(x=x):
    with self.assertRaises(ValueError): validate(x)
 def test_input_not_mutated_and_deterministic(self):
  x={'task':'rank_level','data_state':'synthetic'};before=json.dumps(x,sort_keys=True)
  self.assertEqual(select(x),select(x));self.assertEqual(json.dumps(x,sort_keys=True),before)

 def test_ring_not_excluded_by_category_count(self):
  for count in (2,5,8,12):
   with self.subTest(count=count):
    r=select({'task':'part_to_whole','whole_defined':True,'components_disjoint':True,'category_count':count,'requested_chart':'doughnut'})
    self.assertIn('doughnut',[x['chart'] for x in r['recommendations']])
    self.assertFalse(r['warnings'])
 def test_single_target_ring_is_valid_candidate(self):
  r=select({'task':'target','actual':91.23,'target':100,'direction':'higher','comparison_compatible':True,'requested_chart':'doughnut'})
  self.assertIn('doughnut',[x['chart'] for x in r['recommendations']]);self.assertFalse(r['warnings']);self.assertEqual(r['selected'],'doughnut')
 def test_ring_does_not_hide_target_overflow(self):
  r=select({'task':'target','actual':160,'target':100,'direction':'higher'})
  self.assertEqual(r['selected'],'progress');self.assertNotIn('doughnut',[x['chart'] for x in r['recommendations']])


 def test_explicit_unknown_denominator_blocks_share(self):
  r=select(dict(task='part_to_whole',whole_defined=True,components_disjoint=True,denominator_known=False))
  self.assertEqual(r['status'],'conditional');self.assertEqual(r['selected'],'ordered_bar')
  self.assertFalse({'stacked','treemap','doughnut'} & {x['chart'] for x in r['recommendations']})
 def test_unknown_rate_denominator_preserves_as_table(self):
  r=select(dict(task='part_to_whole',whole_defined=True,components_disjoint=True,denominator_known=False,metric_kind='rate'))
  self.assertEqual(r['selected'],'summary_table');self.assertEqual(r['status'],'conditional')
  self.assertNotIn('ordered_bar',[x['chart'] for x in r['recommendations']])
 def test_unknown_denominator_requested_ring_not_restored(self):
  r=select(dict(task='part_to_whole',whole_defined=True,components_disjoint=True,has_hierarchy=True,denominator_known=False,requested_chart='doughnut'))
  self.assertNotEqual(r['selected'],'doughnut');self.assertNotIn('treemap',[x['chart'] for x in r['recommendations']]);self.assertTrue(r['warnings'])
 def test_incompatible_target_no_progress_or_difference(self):
  for direction in ('higher','lower','range'):
   r=select(dict(task='target',actual=60,target=480,direction=direction,comparison_compatible=False))
   self.assertEqual(r['selected'],'summary_table');self.assertEqual(r['status'],'conditional')
   self.assertEqual([x['chart'] for x in r['recommendations']],['summary_table'])
 def test_mixed_units_override_compatible_target(self):
  r=select(dict(task='target',actual=60,target=480,direction='higher',comparison_compatible=True,multiple_units=True))
  self.assertEqual(r['selected'],'summary_table');self.assertEqual(r['status'],'conditional')
 def test_unknown_target_compatibility_never_proposed(self):
  for extra in ({},{'comparison_compatible':None}):
   r=select(dict(task='target',actual=60,target=480,direction='higher',**extra))
   self.assertEqual(r['selected'],'progress');self.assertEqual(r['status'],'conditional');self.assertTrue(r['warnings'])
 def test_compatibility_not_truthy_string(self):
  with self.assertRaises(ValueError):select(dict(task='target',comparison_compatible='false'))
 def test_compatible_target_and_legacy_count_stay_available(self):
  r=select(dict(task='target',actual=60,target=480,direction='higher',comparison_compatible=True))
  self.assertEqual(r['status'],'proposed');self.assertEqual(r['selected'],'progress')
  r=select(dict(task='part_to_whole',metric_kind='count',whole_defined=True,components_disjoint=True))
  self.assertEqual(r['status'],'proposed');self.assertIn('doughnut',[x['chart'] for x in r['recommendations']])


 def test_explicit_null_denominator_blocks_share(self):
  r=select(dict(task='part_to_whole',whole_defined=True,components_disjoint=True,denominator_known=None))
  self.assertEqual(r['status'],'conditional');self.assertEqual(r['selected'],'ordered_bar')
  self.assertNotIn('doughnut',[x['chart'] for x in r['recommendations']])
 def test_rate_missing_or_null_denominator_table(self):
  for extra in ({},{'denominator_known':None}):
   r=select(dict(task='part_to_whole',metric_kind='rate',whole_defined=True,components_disjoint=True,**extra))
   self.assertEqual(r['selected'],'summary_table');self.assertEqual(r['status'],'conditional')
 def test_unknown_rate_denominator_overrides_bad_parts_but_not_other_tasks(self):
  for extra in ({},{'whole_defined':False,'components_disjoint':False}):
   r=select(dict(task='part_to_whole',metric_kind='rate',**extra))
   self.assertEqual([x['chart'] for x in r['recommendations']],['summary_table']);self.assertEqual(r['status'],'conditional')
  r=select(dict(task='part_to_whole',metric_kind='rate',whole_defined=True,components_disjoint=True,denominator_known=True))
  self.assertEqual(r['status'],'proposed');self.assertIn('doughnut',[x['chart'] for x in r['recommendations']])
  self.assertEqual(select(dict(task='magnitude',metric_kind='rate'))['selected'],'bar')

if __name__=='__main__':unittest.main(verbosity=2)
