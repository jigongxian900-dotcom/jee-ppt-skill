import unittest

from validate_scene_contract import validate_documents


def valid_docs():
    page_spec = {
        "schema_version": "slide-master/page-spec-v1",
        "deck_id": "demo",
        "title": "Demo",
        "audience": "manager",
        "delivery_mode": "read_alone",
        "sources": [{"source_id": "src-1", "locator": "source.csv", "status": "verified"}],
        "pages": [{
            "page_id": "p01",
            "order": 1,
            "page_job": "Explain the change",
            "takeaway": "Revenue increased",
            "claims": [{
                "claim_id": "claim-1",
                "text": "Revenue increased",
                "status": "verified",
                "source_refs": ["src-1"]
            }],
            "elements": [{
                "element_id": "title-1",
                "kind": "text",
                "role": "title",
                "content": "Revenue increased",
                "editability": "native_text",
                "source_refs": ["src-1"],
                "data_refs": ["claim-1"],
                "depends_on": ["claim-1"],
                "on_change": "recheck_claim"
            }]
        }]
    }
    scene = {
        "schema_version": "slide-master/scene-v1",
        "deck_id": "demo",
        "page_id": "p01",
        "canvas": {"width": 1920, "height": 1080, "unit": "px"},
        "objects": [{
            "object_id": "obj-title-1",
            "element_ref": "title-1",
            "kind": "text",
            "bbox": [80, 60, 800, 120],
            "z_index": 1
        }],
        "relationships": []
    }
    return page_spec, [scene]


class ContractTests(unittest.TestCase):
    def test_valid_contract_passes(self):
        page_spec, scenes = valid_docs()
        self.assertEqual(validate_documents(page_spec, scenes), [])

    def test_unknown_source_fails(self):
        page_spec, scenes = valid_docs()
        page_spec["pages"][0]["claims"][0]["source_refs"] = ["missing"]
        self.assertTrue(any("unknown source_ref" in e for e in validate_documents(page_spec, scenes)))

    def test_derived_claim_requires_formula(self):
        page_spec, scenes = valid_docs()
        claim = page_spec["pages"][0]["claims"][0]
        claim["status"] = "derived"
        self.assertTrue(any("requires formula" in e for e in validate_documents(page_spec, scenes)))

    def test_scene_outside_canvas_fails(self):
        page_spec, scenes = valid_docs()
        scenes[0]["objects"][0]["bbox"] = [1800, 1000, 200, 100]
        self.assertTrue(any("outside the canvas" in e for e in validate_documents(page_spec, scenes)))

    def test_missing_element_reference_fails(self):
        page_spec, scenes = valid_docs()
        scenes[0]["objects"][0]["element_ref"] = "not-there"
        self.assertTrue(any("does not exist" in e for e in validate_documents(page_spec, scenes)))

    def test_duplicate_ids_fail(self):
        page_spec, scenes = valid_docs()
        page_spec["pages"].append(dict(page_spec["pages"][0]))
        self.assertTrue(any("duplicate ID" in e for e in validate_documents(page_spec, scenes)))


if __name__ == "__main__":
    unittest.main()
