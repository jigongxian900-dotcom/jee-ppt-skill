import unittest
from jee_visual_preflight import route_cards
class Roles(unittest.TestCase):
 def test_preserve_identity(self):
  with self.assertRaisesRegex(ValueError,"not allowed"):
   route_cards([{"id":"logo","sha256":"a"*64,"source_kind":"identity","treatment":"bind_plate"}])
 def test_bind_real_chart(self):
  v={"id":"bars","sha256":"a"*64,"source_kind":"evidence","treatment":"redraw_from_data"}
  with self.assertRaisesRegex(ValueError,"fact source"):route_cards([v])
  v["source_table"]="sales.csv"
  self.assertEqual(route_cards([v])["bars"]["sha256"],"a"*64)

