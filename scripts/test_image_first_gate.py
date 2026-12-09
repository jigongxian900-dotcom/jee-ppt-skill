import tempfile,unittest
from pathlib import Path
from hashlib import sha256
from image_first_gate import POLICY, generation_errors, requires_formal_route, validate_native_handoff


class ImageFirstTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.root=Path(t.name)
        def artifact(name,data):
            (self.root/name).write_bytes(data)
            return dict(path=name,sha256=sha256(data).hexdigest())
        self.req=artifact("request.json",b"fixture input")
        self.img=artifact("raw.png",b"fixture payload - image content validated in whole_slide_gate")
        self.selected=dict(sha256=self.img["sha256"],request_record=self.req,generation=dict(
            medium="image_generation",canvas="whole_slide",backend="fixture",request_sha256=self.req["sha256"],
            output_sha256=self.img["sha256"],raw_output=self.img))
        self.project=dict(owner="owner",image_first_policy=POLICY,delivery_intent="whole_images",
                          pages=[dict(slide_id="p1",selected_visual=self.selected)])

    def test_native_before_approval_blocked(self):
        with self.assertRaisesRegex(ValueError,"Image-only"): validate_native_handoff(self.project,self.root)
        self.project["delivery_intent"]="editable_after_visual"
        with self.assertRaisesRegex(ValueError,"confirmed request"): validate_native_handoff(self.project,self.root)

    def test_owner_confirmation_binds_all_actual_images(self):
        self.project.update(delivery_intent="editable_after_visual",editable_handoff=dict(approved=True,by="owner",
            record_id="fixture-confirmation",selected_visuals=[dict(slide_id="p1",image_sha256=self.img["sha256"])]))
        validate_native_handoff(self.project,self.root)
        (self.root/"raw.png").write_bytes(b"changed bytes")
        with self.assertRaisesRegex(ValueError,"original_image_changed"):validate_native_handoff(self.project,self.root)

    def test_rendered_chart_is_not_generation(self):
        self.selected["generation"]["medium"]="powerpoint_render"
        self.assertEqual(generation_errors(self.project,self.root,{"p1"})[0]["code"],"original_image_receipt_missing")

    def test_nested_source_exact_cannot_use_unmarked_formal_producer(self):
        self.assertTrue(requires_formal_route({"pages":[{"first_draft_standard":"source_exact_v1"}]}))
        self.assertTrue(requires_formal_route({"visual_route":"whole_slide_v1"}))
        self.assertFalse(requires_formal_route({"pages":[{"id":"old-project"}]}))
