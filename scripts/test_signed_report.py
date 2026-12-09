import unittest,copy
from engine import compile_page
from report_first_draft import verify_composition
from signed_bar_proof import METHOD,verify_scene
from source_plot_proof import chart_proof,verify_proofs
from pathlib import Path
from tempfile import TemporaryDirectory

class SignedProofTests(unittest.TestCase):
    def setUp(self):
        self.size=[1600,900]
        self.chart={"id":"primary","type":"chart","at":[40,210],"spec":{"kind":"bar","width":1040,"height":400,
            "value_min":-200,"value_max":400,"value_major_unit":100,"data_labels":True,
            "data":{"categories":["Vietnam","Indonesia","Malaysia","Thailand","Philippines","Singapore"],
                    "series":[{"name":"Delivery","values":[175,260,145,110,85,25]},
                              {"name":"Store","values":[120,-140,90,-60,160,80]}]}}}
        self.page={"id":"report","title":"Report","plot_authority":METHOD,"focal_point_id":"primary","components":[self.chart]}

    def test_frozen_signs_and_geometry(self):
        r=verify_composition(self.page,self.size)
        self.assertEqual(len(r["marks"]),12)
        self.assertEqual({c for c,s,v in r["marks"] if v<0},{"Indonesia","Thailand"})

    def test_shift_bar_across_zero_rejected_even_with_correct_label(self):
        scene=compile_page(self.page,self.size)
        bar=next(o for o in scene["ops"] if o["id"]=="primary--s1-bar0")
        bar["x"]-=bar["w"]
        with self.assertRaisesRegex(ValueError,"Wrong sign"):
            verify_scene(scene,self.chart)

    def test_active_zero_and_missing_are_not_faked(self):
        a=self.chart["spec"]["data"]["series"][1]["values"]
        a[0]=None; a[1]=0
        self.assertEqual(len(verify_composition(self.page,self.size)["marks"]),10)

    def test_substitute_raster_or_other_hero_is_rejected(self):
        self.page["focal_point_id"]="illustration"
        with self.assertRaisesRegex(ValueError,"primary evidence"):
            verify_composition(self.page,self.size)

    def test_foreground_cannot_paint_over_hero(self):
        self.page["components"].append({"id":"cover","type":"primitives","ops":[
            {"kind":"rect","id":"cover","x":80,"y":300,"w":60,"h":50,"color":"#FFFFFF"}]})
        with self.assertRaisesRegex(ValueError,"covers"):
            verify_composition(self.page,self.size)

    def test_same_total_case_must_refresh_changed_proof(self):
        deck={"size":self.size,"pages":[self.page]}
        svg,rec=chart_proof(deck,"report","primary")
        with TemporaryDirectory() as d:
            p=Path(d);(p/"primary.svg").write_bytes(svg)
            manifest={"pages":[{"slide_id":"report","page_role":"data","plot_proof":{**rec,"svg_path":"primary.svg"}}]}
            verify_proofs(deck,manifest,p)
            # Same total: move 180 from first country to second, signs/geometry change.
            self.chart["spec"]["data"]["series"][1]["values"][:2]=[-60,40]
            self.assertEqual(sum(self.chart["spec"]["data"]["series"][1]["values"]),250)
            with self.assertRaisesRegex(ValueError,"changed"):
                verify_proofs(deck,manifest,p)

    def test_explicit_zero_domain_required(self):
        self.chart["spec"]["value_min"]=1
        self.chart["spec"]["data"]["series"][1]["values"]=[50]*6
        with self.assertRaisesRegex(ValueError,"zero baseline"):
            verify_composition(self.page,self.size)

    def test_rejects_non_numeric_and_duplicate_inputs(self):
        self.chart["spec"]["data"]["series"][1]["values"][0]="120"
        with self.assertRaises((TypeError,ValueError)):
            verify_composition(self.page,self.size)
        self.chart["spec"]["data"]["series"][1]["values"][0]=120
        self.chart["spec"]["data"]["categories"][1]="Vietnam"
        with self.assertRaisesRegex(ValueError,"unique"):
            verify_composition(self.page,self.size)

if __name__=="__main__":
    unittest.main()

