import copy
import tempfile
import unittest
from pathlib import Path

from source_plot_proof import METHOD, chart_proof, verify_proofs


class SourcePlotProofTests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        self.chart = {'id':'chart','type':'chart','at':[30,40],'spec':{'kind':'waterfall','native_waterfall':True,
                      'data':{'start':100,'end':85,'changes':[{'name':'Gain','value':15},{'name':'Loss','value':-30}]}}}
        self.deck = {'size':[1600,900],'pages':[{'id':'p','plot_authority':METHOD,'components':[self.chart]}]}
        vector, receipt = chart_proof(self.deck,'p','chart')
        self.path = self.root/'chart.svg'
        self.path.write_bytes(vector)
        self.project = {'pages':[{'slide_id':'p','page_role':'data','plot_proof':{**receipt,'svg_path':'chart.svg'}}]}

    def check(self):
        verify_proofs(self.deck,self.project,self.root)

    def test_original_geometry_passes(self):
        self.check()

    def test_edited_even_if_control_total_updated(self):
        self.chart['spec']['data']['changes'][1]['value'] = -40
        self.chart['spec']['data']['end'] = 75
        with self.assertRaisesRegex(ValueError,'changed'):
            self.check()

    def test_manual_svg_mutation_fails(self):
        self.path.write_bytes(self.path.read_bytes()+b' ')
        with self.assertRaisesRegex(ValueError,'changed'):
            self.check()

    def test_declared_route_cannot_drop_receipt(self):
        del self.project['pages'][0]['plot_proof']
        with self.assertRaisesRegex(ValueError,'Missing'):
            self.check()

    def test_control_from_evidence_is_required(self):
        del self.chart['spec']['data']['end']
        with self.assertRaisesRegex(ValueError,'control total'):
            self.check()

    def test_broken_control_and_truncated_scale_fail(self):
        for edit in ({'value_min':1},{'data':{'start':100,'end':98,'changes':[{'name':'Loss','value':-5}]}}):
            with self.subTest(edit=edit):
                deck=copy.deepcopy(self.deck)
                deck['pages'][0]['components'][0]['spec'].update(edit)
                with self.assertRaises(ValueError):
                    chart_proof(deck,'p','chart')

    def test_old_source_without_claim_unaffected(self):
        del self.deck['pages'][0]['plot_authority']
        del self.project['pages'][0]['plot_proof']
        self.check()

