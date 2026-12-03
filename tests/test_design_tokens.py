import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import design_tokens

class DesignTokenTests(unittest.TestCase):
    def manifest(self):
        return {"name":"demo","direction":"ltr","colors":{"black":"#000000","white":"#FFFFFF"},"contrast_pairs":[{"foreground":"white","background":"black"}],"spacing":{"2":8}}
    def test_wcag_contrast_reference_pair(self):
        self.assertEqual(round(design_tokens.contrast("#000000","#FFFFFF"),2),21.0)
    def test_valid_manifest_generates_logical_direction_tokens(self):
        data=self.manifest(); out=design_tokens.css(data)
        self.assertIn("direction: ltr",out); self.assertIn("--color-black",out); self.assertEqual(design_tokens.validate(data)[0]["pass"],True)
    def test_spacing_tokens_use_valid_css_prefix(self):
        out=design_tokens.css(self.manifest())
        self.assertIn("--space-2: 8px;",out)
        self.assertNotIn("--spacin-2",out)
    def test_rtl_direction_is_supported(self):
        data=self.manifest(); data["direction"]="rtl"
        self.assertIn("direction: rtl",design_tokens.css(data))
    def test_bad_color_or_token_rejected(self):
        data=self.manifest(); data["colors"]["red;display"]="#fff"
        with self.assertRaises(ValueError): design_tokens.css(data)
    def test_empty_contrast_pairs_rejected(self):
        data=self.manifest(); data["contrast_pairs"]=[]
        with self.assertRaisesRegex(ValueError,"non-empty array"):
            design_tokens.validate(data)
    def test_malformed_contrast_pair_has_clear_error(self):
        data=self.manifest(); data["contrast_pairs"]=["white on black"]
        with self.assertRaisesRegex(ValueError,"must be an object"):
            design_tokens.validate(data)
    def test_low_contrast_fails_cli(self):
        data=self.manifest(); data["contrast_pairs"][0]={"foreground":"black","background":"black"}
        with tempfile.TemporaryDirectory() as tmp:
            inp=Path(tmp)/"t.json"; out=Path(tmp)/"t.css"; inp.write_text(json.dumps(data))
            run=subprocess.run([sys.executable,str(ROOT/"scripts/design_tokens.py"),str(inp),"--css",str(out)],capture_output=True,text=True)
            self.assertEqual(run.returncode,2); self.assertIn('"pass": false',run.stdout)
    def test_three_product_profiles_load(self):
        self.assertEqual(len(list((ROOT/"examples").glob("*.json"))),3)
        for path in (ROOT/"examples").glob("*.json"):
            data=json.loads(path.read_text()); self.assertTrue(all(p["pass"] for p in design_tokens.validate(data)),path.name)

if __name__=="__main__": unittest.main()
