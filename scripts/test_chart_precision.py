import unittest
from chart_precision import precision_direction,check_precision

class PrecisionTests(unittest.TestCase):
    def setup_case(self):
        return {"chart_precision":{"policy":"linear_marks_v1","values":{"p":22,"m":-6,"s":2,"t":18},"ticks":[-10,0,10,20,30],"tolerance":1}}
    def proof(self):return {"ticks_px":[50,150,250,350,450],"marks_px":{"p":370,"m":90,"s":170,"t":330}}
    def test_valid(self):
        self.assertEqual(check_precision(self.setup_case(),self.proof())["m"],-6)
    def test_wrong_signed_length(self):
        p=self.proof();p["marks_px"]["m"]=110
        with self.assertRaisesRegex(ValueError,"outside tolerance"):check_precision(self.setup_case(),p)
    def test_modified_zero_line(self):
        p=self.proof();p["ticks_px"][1]=180
        with self.assertRaisesRegex(ValueError,"shifted"):check_precision(self.setup_case(),p)
    def test_missing_probe_is_a_failure(self):
        with self.assertRaisesRegex(ValueError,"missing rendered"):check_precision(self.setup_case(),None)
    def test_add_to_prompt_without_printing_internal_schema(self):
        s=precision_direction(self.setup_case())
        self.assertIn("正负共用零线",s)
        self.assertNotIn("linear_marks",s)

class LatticeTests(unittest.TestCase):
    def fixture(self):
        spec={"policy":"linear_marks_v1","axis_visibility":"hidden","ticks":[0,5,10],
              "scale_anchors":{"start":0,"mid":5,"end":10},
              "equal_lattice":{"segments":10,"anchor_ids":["start","mid","end"]},
              "values":{"north":8,"middle":9,"south":7},"tolerance":0.2}
        obs={"anchors_px":{"start":100,"mid":350,"end":600},
             "anchor_evidence":{"start":"track left","mid":"center notch","end":"track right"},
             "origins_px":{"north":100,"middle":100,"south":100},
             "marks_px":{"north":500,"middle":550,"south":450}}
        return {"chart_precision":spec},obs
    def test_exact_plus_prompt(self):
        b,p=self.fixture()
        self.assertEqual(check_precision(b,p)["north"],8)
        self.assertIn("north",precision_direction(b))
    def test_prior_failure_774(self):
        b,p=self.fixture();p["marks_px"]["north"]=487
        with self.assertRaisesRegex(ValueError,"outside tolerance"):check_precision(b,p)
    def test_shifted_witness(self):
        b,p=self.fixture();p["anchors_px"]["mid"]=369
        with self.assertRaisesRegex(ValueError,"shifted"):check_precision(b,p)
    def test_shifted_origin(self):
        b,p=self.fixture();p["origins_px"]["north"]=116
        with self.assertRaisesRegex(ValueError,"row origin"):check_precision(b,p)
    def test_narrow_plot(self):
        b,p=self.fixture();p["anchors_px"]={"start":100,"mid":140,"end":180}
        with self.assertRaisesRegex(ValueError,"too narrow"):check_precision(b,p)
    def test_duplicate_physical_witness(self):
        b,p=self.fixture();p["anchor_evidence"]["mid"]="track left"
        with self.assertRaisesRegex(ValueError,"separate physical"):check_precision(b,p)
    def test_support_instructions_compiled(self):
        from chart_precision import support_lattice_directions
        b,_=self.fixture()
        self.assertIn("north",support_lattice_directions({"design_due_diligence":{"scale_groups":{"panel":b["chart_precision"]}}})[0])

    def test_threshold_must_preserve_decision_side(self):
        b,p=self.fixture();b["chart_precision"]["equal_lattice"]["thresholds"]={"goal":7.9}
        p["thresholds_px"]={"goal":499}
        p["marks_px"]["north"]=495
        with self.assertRaisesRegex(ValueError,"wrong side"):check_precision(b,p)
        p["marks_px"]["north"]=500
        self.assertEqual(check_precision(b,p)["north"],8)
