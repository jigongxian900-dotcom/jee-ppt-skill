import unittest
from engine import component
class AdvancedChartCompilerTests(unittest.TestCase):
 def compile(self,spec):return component({'id':'test-chart','type':'chart','spec':spec})[0]
 def test_waterfall_uses_floating_increment_bars_and_connectors(self):
  ops=self.compile({'kind':'waterfall','title':'Bridge','data':{'start':100,'changes':[{'name':'Up','value':20},{'name':'Down','value':-5}],'end':115}})
  self.assertEqual(len([o for o in ops if o['id'].endswith('connector-1')]),1)
  self.assertTrue(any(o['id'].endswith('bar-1') and o['h']>0 for o in ops))
 def test_waterfall_mismatch_fails_closed(self):
  with self.assertRaises(ValueError):self.compile({'kind':'waterfall','title':'Bridge','data':{'start':100,'changes':[{'name':'Up','value':20}],'end':125}})
 def test_dumbbell_requires_exactly_two_series(self):
  with self.assertRaises(ValueError):self.compile({'kind':'dumbbell','title':'Compare','data':{'categories':['A'],'series':[{'values':[1]}]}})
 def test_bullet_has_actual_bar_and_target_marker(self):
  ops=self.compile({'kind':'bullet','title':'KPI','axis_max':100,'data':{'rows':[{'name':'Revenue','actual':80,'target':90,'ranges':[60,85]}]}})
  self.assertTrue(any('actual-0' in o['id'] for o in ops));self.assertTrue(any('target-0' in o['id'] for o in ops))
 def test_combo_requires_explicit_dual_axes(self):
  with self.assertRaises(ValueError):self.compile({'kind':'combo','title':'Combo','data':{'categories':['Jan'],'series':[]}})
 def test_combo_maps_each_series_to_explicit_axis(self):
  ops=self.compile({'kind':'combo','title':'Combo','data':{'categories':['Jan','Feb'],'axes':{'left':{'min':0,'max':100,'unit':'RMB'},'right':{'min':0,'max':10,'unit':'%'}},'series':[{'name':'Revenue','kind':'bar','axis':'left','values':[50,60]},{'name':'Rate','kind':'line','axis':'right','values':[5,7]}]}})
  self.assertTrue(any('line-1' in o['id'] for o in ops));self.assertTrue(any('right-tick' in o['id'] for o in ops))
 def test_distribution_requires_ordered_observed_statistics(self):
  with self.assertRaises(ValueError):self.compile({'kind':'distribution','title':'Box','data':{'stats':[{'name':'A','whisker_low':1,'q1':3,'median':2,'q3':4,'whisker_high':5}]}})
 def test_distribution_rejects_outlier_inside_whisker(self):
  with self.assertRaises(ValueError):self.compile({'kind':'distribution','title':'Box','data':{'stats':[{'name':'A','whisker_low':1,'q1':2,'median':3,'q3':4,'whisker_high':6,'outliers':[5]}]}})
 def test_distribution_uses_box_and_whiskers(self):
  ops=self.compile({'kind':'distribution','title':'Distribution','data':{'stats':[{'name':'A n=40','whisker_low':1,'q1':2,'median':3,'q3':4,'whisker_high':6,'outliers':[8]}]}})
  self.assertTrue(any('box-0' in o['id'] for o in ops));self.assertTrue(any('whisker-0' in o['id'] for o in ops));self.assertTrue(any('outlier-0-0' in o['id'] for o in ops))
 def test_bump_draws_paths_and_points_per_item(self):
  ops=self.compile({'kind':'bump','title':'Rank','data':{'categories':['M1','M2','M3'],'items':[{'name':'A','ranks':[1,2,1]},{'name':'B','ranks':[2,1,2]}]}})
  self.assertTrue(any('line-0' in o['id'] for o in ops));self.assertTrue(any('pt-0-' in o['id'] for o in ops))
 def test_bump_requires_items(self):
  with self.assertRaises(ValueError):self.compile({'kind':'bump','title':'Rank','data':{'categories':['M1'],'items':[]}})
 def test_gantt_draws_bars_within_range(self):
  ops=self.compile({'kind':'gantt','title':'Plan','data':{'columns':['W1','W2','W3'],'tasks':[{'name':'A','start':0,'span':2,'label':'2w'}]}})
  self.assertTrue(any('bar-0' in o['id'] for o in ops))
 def test_gantt_rejects_out_of_range_task(self):
  with self.assertRaises(ValueError):self.compile({'kind':'gantt','title':'Plan','data':{'columns':['W1','W2'],'tasks':[{'name':'A','start':1,'span':3}]}})
 def test_radar_draws_rings_and_polygons(self):
  ops=self.compile({'kind':'radar','title':'R','data':{'axes':['A','B','C'],'series':[{'name':'S','values':[3,4,5]}]}})
  self.assertTrue(any('ring-1' in o['id'] for o in ops));self.assertTrue(any('poly-0' in o['id'] for o in ops))
 def test_radar_rejects_wrong_value_count(self):
  with self.assertRaises(ValueError):self.compile({'kind':'radar','title':'R','data':{'axes':['A','B','C'],'series':[{'name':'S','values':[3,4]}]}})
 def test_heatmap_draws_cells(self):
  ops=self.compile({'kind':'heatmap','title':'H','data':{'columns':['C1','C2'],'rows':[{'name':'R1','values':[1,2]}]}})
  self.assertTrue(any('cell-0-0' in o['id'] for o in ops))
 def test_funnel_rejects_increasing_values(self):
  with self.assertRaises(ValueError):self.compile({'kind':'funnel','title':'F','data':{'stages':[{'name':'A','value':10},{'name':'B','value':20}]}})
 def test_funnel_draws_segments(self):
  ops=self.compile({'kind':'funnel','title':'F','data':{'stages':[{'name':'A','value':100},{'name':'B','value':40}]}})
  self.assertTrue(any('seg-0' in o['id'] for o in ops))
 def test_pareto_draws_sorted_bars_and_cumulative_line(self):
  ops=self.compile({'kind':'pareto','title':'P','data':{'items':[{'name':'A','value':50},{'name':'B','value':30},{'name':'C','value':20}]}})
  self.assertTrue(any('cumline' in o['id'] for o in ops));self.assertTrue(any('ref-80' in o['id'] for o in ops))
 def test_pareto_rejects_negative(self):
  with self.assertRaises(ValueError):self.compile({'kind':'pareto','title':'P','data':{'items':[{'name':'A','value':-1}]}})
 def test_sankey_draws_flows(self):
  ops=self.compile({'kind':'sankey','title':'S','data':{'nodes':['A','B'],'links':[{'source':'A','target':'B','value':10}]}})
  self.assertTrue(any('flow-0' in o['id'] for o in ops))
 def test_sankey_rejects_unknown_node(self):
  with self.assertRaises(ValueError):self.compile({'kind':'sankey','title':'S','data':{'nodes':['A'],'links':[{'source':'A','target':'Z','value':10}]}})
 def test_treemap_draws_cells(self):
  ops=self.compile({'kind':'treemap','title':'T','data':{'items':[{'name':'A','value':50},{'name':'B','value':30}]}})
  self.assertTrue(any('cell-0' in o['id'] for o in ops))
 def test_butterfly_needs_both_sides(self):
  with self.assertRaises(ValueError):self.compile({'kind':'butterfly','title':'B','data':{'categories':['X'],'left':{'values':[1]}}})
 def test_gauge_rejects_out_of_range(self):
  with self.assertRaises(ValueError):self.compile({'kind':'gauge','title':'G','data':{'value':120,'min':0,'max':100}})
 def test_gauge_draws_value_arc(self):
  ops=self.compile({'kind':'gauge','title':'G','data':{'value':50,'min':0,'max':100}})
  self.assertTrue(any('gauge-val' in o['id'] for o in ops))
 def test_histogram_draws_bars(self):
  ops=self.compile({'kind':'histogram','title':'H','data':{'bins':[{'label':'a','count':5},{'label':'b','count':9}]}})
  self.assertTrue(any('bar-0' in o['id'] for o in ops))
 def test_bubble_requires_points(self):
  with self.assertRaises(ValueError):self.compile({'kind':'bubble','title':'B','data':{'points':[]}})
 def test_matrix2x2_requires_four_quadrants(self):
  with self.assertRaises(ValueError):self.compile({'kind':'matrix2x2','title':'M','data':{'quadrants':['Q1']}})
 def test_progress_draws_fills(self):
  ops=self.compile({'kind':'progress','title':'P','data':{'rows':[{'name':'A','value':80}]}})
  self.assertTrue(any('fill-0' in o['id'] for o in ops))
 def test_sunburst_draws_segments(self):
  ops=self.compile({'kind':'sunburst','title':'S','data':{'rings':[[{'name':'A','value':1}],[{'name':'a','value':1}]]}})
  self.assertTrue(any('seg-' in o['id'] for o in ops))
 def test_stacked_draws_stacked_segments(self):
  ops=self.compile({'kind':'stacked','title':'S','data':{'categories':['Q1'],'series':[{'name':'S1','values':[10]},{'name':'S2','values':[20]}]}})
  self.assertTrue(any('seg-0-0' in o['id'] for o in ops));self.assertTrue(any('seg-0-1' in o['id'] for o in ops))
 def test_stacked_series_must_match_categories(self):
  with self.assertRaises(ValueError):self.compile({'kind':'stacked','title':'S','data':{'categories':['Q1','Q2'],'series':[{'name':'S1','values':[10]}]}})
 def test_calendar_heat_draws_cells(self):
  ops=self.compile({'kind':'calendar_heat','title':'C','data':{'days':[{'week':0,'day':0,'value':3}]}})
  self.assertTrue(any('cell-0-0' in o['id'] for o in ops))
 def test_candlestick_rejects_bad_ohlc(self):
  with self.assertRaises(ValueError):self.compile({'kind':'candlestick','title':'K','data':{'candles':[{'open':10,'high':8,'low':9,'close':11}]}})
 def test_candlestick_draws_body(self):
  ops=self.compile({'kind':'candlestick','title':'K','data':{'candles':[{'open':10,'high':15,'low':8,'close':13}]}})
  self.assertTrue(any('body-0' in o['id'] for o in ops))
 def test_parallel_requires_matching_values(self):
  with self.assertRaises(ValueError):self.compile({'kind':'parallel','title':'P','data':{'axes':['A','B','C'],'items':[{'name':'X','values':[1,2]}]}})
 def test_violin_draws_body(self):
  ops=self.compile({'kind':'violin','title':'V','data':{'groups':[{'name':'G','samples':[1,2,3]}]}})
  self.assertTrue(any('body-0' in o['id'] for o in ops))
 def test_ridgeline_requires_two_groups(self):
  with self.assertRaises(ValueError):self.compile({'kind':'ridgeline','title':'R','data':{'groups':[{'name':'G','samples':[1]}]}})
 def test_jitter_draws_points(self):
  ops=self.compile({'kind':'jitter','title':'J','data':{'groups':[{'name':'G','values':[1,2]}]}})
  self.assertTrue(any('pt-0-' in o['id'] for o in ops))
 def test_stream_requires_two_series(self):
  with self.assertRaises(ValueError):self.compile({'kind':'stream','title':'S','data':{'categories':['A'],'series':[{'name':'S1','values':[1]}]}})
 def test_pictorial_draws_symbols(self):
  ops=self.compile({'kind':'pictorial','title':'P','data':{'items':[{'name':'A','value':20}],'unit_value':5}})
  self.assertTrue(any('sym-0-' in o['id'] for o in ops))
 def test_spectrum_draws_point(self):
  ops=self.compile({'kind':'spectrum','title':'S','data':{'items':[{'name':'X','value':50}]}})
  self.assertTrue(any('pt-0' in o['id'] for o in ops))
 def test_waffle_draws_100_cells(self):
  ops=self.compile({'kind':'waffle','title':'W','data':{'items':[{'name':'A','value':60},{'name':'B','value':40}]}})
  self.assertTrue(len([o for o in ops if 'cell-' in o['id']])==100)
 def test_chord_requires_square_matrix(self):
  with self.assertRaises(ValueError):self.compile({'kind':'chord','title':'C','data':{'nodes':['A','B'],'matrix':[[0,1]]}})
 def test_chord_draws_chords(self):
  ops=self.compile({'kind':'chord','title':'C','data':{'nodes':['A','B'],'matrix':[[0,5],[5,0]]}})
  self.assertTrue(any('chord-' in o['id'] for o in ops))
if __name__=='__main__':unittest.main(verbosity=2)


