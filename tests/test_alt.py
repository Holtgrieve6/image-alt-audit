from pathlib import Path
import tempfile
import unittest
from alt_audit import inspect_html,run
ROOT=Path(__file__).parent.parent
class AltTests(unittest.TestCase):
    def test_missing(self):
        row=inspect_html('<img src="a.png">')[0]
        self.assertEqual(row['status'],'missing');self.assertFalse(row['alt_present'])
    def test_empty_not_missing(self):
        row=inspect_html('<img alt="">')[0]
        self.assertEqual(row['status'],'empty_review');self.assertTrue(row['alt_present'])
    def test_valueless_alt_review(self):
        self.assertEqual(inspect_html('<img alt>')[0]['status'],'empty_review')
    def test_whitespace(self):
        self.assertEqual(inspect_html('<img alt="  ">')[0]['status'],'whitespace_review')
    def test_text_entities(self):
        self.assertEqual(inspect_html('<img alt="A &amp; B">')[0]['alt'],'A & B')
    def test_duplicate_attribute_review(self):
        row=inspect_html('<img alt="A" alt="B">')[0]
        self.assertEqual(row['status'],'ambiguous_attributes_review');self.assertEqual(row['alt'],'A')
    def test_hidden_does_not_decide_semantics(self):
        row=inspect_html('<img aria-hidden="true" alt="">')[0]
        self.assertEqual(row['status'],'empty_review');self.assertEqual(row['aria_hidden'],'true')
    def test_source_line(self):
        self.assertEqual(inspect_html('<p>Text</p>\n<img alt="A">')[0]['source_line'],2)
    def test_script_text_is_not_an_image(self):
        self.assertEqual(inspect_html('<script>const x="<img alt=x>";</script>'),[])
    def test_lazy_src_and_srcset_remain_literal(self):
        row=inspect_html('<img data-src="lazy.png" srcset="a.png 1x, b.png 2x" alt="A">')[0]
        self.assertEqual(row['data_src'],'lazy.png');self.assertIn('2x',row['srcset'])
    def test_demo_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            result=run(ROOT/'fixtures/manifest.json',Path(directory)/'out')
            self.assertEqual(result['images'],6)
            self.assertEqual(result['image_statuses'],{'missing':1,'empty_review':1,'text_present':2,'whitespace_review':1,'ambiguous_attributes_review':1})
    def test_output_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            out=Path(directory)/'out';run(ROOT/'fixtures/manifest.json',out)
            original=(out/'images.csv').read_bytes()
            with self.assertRaises(FileExistsError):run(ROOT/'fixtures/manifest.json',out)
            self.assertEqual((out/'images.csv').read_bytes(),original)
