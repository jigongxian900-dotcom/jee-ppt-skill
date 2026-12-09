import unittest

from impact_report import resolve_impact
from test_scene_contract import valid_docs


class ImpactReportTests(unittest.TestCase):
    def test_source_change_reaches_claim_element_and_scene_object(self):
        page_spec, scenes = valid_docs()
        result = resolve_impact(page_spec, ["src-1"], scenes)
        self.assertEqual(result["affected_pages"][0]["page_id"], "p01")
        self.assertEqual(result["affected_pages"][0]["claims"], ["claim-1"])
        self.assertEqual(result["affected_pages"][0]["elements"][0]["element_id"], "title-1")
        self.assertEqual(result["affected_scene_objects"][0]["object_id"], "obj-title-1")

    def test_element_change_reaches_dependent_element(self):
        page_spec, scenes = valid_docs()
        page_spec["pages"][0]["elements"].append({
            "element_id": "caption-1",
            "kind": "text",
            "role": "caption",
            "editability": "native_text",
            "source_refs": [],
            "data_refs": [],
            "depends_on": ["title-1"],
            "on_change": "manual_review"
        })
        result = resolve_impact(page_spec, ["title-1"], scenes)
        ids = {e["element_id"] for e in result["affected_pages"][0]["elements"]}
        self.assertEqual(ids, {"title-1", "caption-1"})

    def test_direct_claim_with_no_links_includes_its_page(self):
        spec = {"pages":[{"page_id":"P2","claims":[{"claim_id":"c2","source_refs":[]}]}]}
        result = resolve_impact(spec, ["c2"])
        self.assertEqual(result["affected_pages"][0]["page_id"], "P2")
        self.assertEqual(result["affected_pages"][0]["claims"], ["c2"])

    def test_missing_source_dependencies_are_visible(self):
        spec = {"sources":[{"source_id":"shared"}],"pages":[{"page_id":"P1"}]}
        result = resolve_impact(spec, ["shared"])
        self.assertEqual(result["affected_pages"], [])
        self.assertEqual(result["untraced_changed_sources"], ["shared"])

    def test_unknown_change_reference_fails_closed(self):
        page_spec, scenes = valid_docs()
        with self.assertRaises(ValueError):
            resolve_impact(page_spec, ["not-a-real-id"], scenes)


if __name__ == "__main__":
    unittest.main()
