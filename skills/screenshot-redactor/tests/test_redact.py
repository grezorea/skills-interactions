import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import redact

def make_ppm(w=4, h=3, rgb=(200, 100, 50)):
    return redact.write_ppm(w, h, bytearray(bytes(rgb) * w * h))

class RedactTests(unittest.TestCase):
    def test_region_blacked_others_unchanged(self):
        w, h, px = redact.read_ppm(make_ppm())
        out = redact.redact_pixels(w, h, px, [{"x": 1, "y": 1, "w": 2, "h": 1}])
        def pixel(x, y): i = (y * w + x) * 3; return tuple(out[i:i+3])
        self.assertEqual(pixel(1, 1), (0, 0, 0))
        self.assertEqual(pixel(2, 1), (0, 0, 0))
        self.assertEqual(pixel(0, 0), (200, 100, 50))
        self.assertEqual(tuple(px[0:3]), (200, 100, 50))  # original untouched

    def test_p3_parsing(self):
        data = b"P3\n2 1\n255\n255 0 0  0 255 0\n"
        w, h, px = redact.read_ppm(data)
        self.assertEqual((w, h), (2, 1))
        self.assertEqual(tuple(px[3:6]), (0, 255, 0))

    def test_out_of_bounds_region_rejected(self):
        problems = redact.validate_regions([{"x": 3, "y": 0, "w": 5, "h": 1}], 4, 3)
        self.assertEqual(len(problems), 1)
        with self.assertRaises(ValueError):
            redact.redact_pixels(4, 3, bytearray(36), [{"x": 3, "y": 0, "w": 5, "h": 1}])

    def test_scan_text_redacts_findings(self):
        text = "mail jane.doe@example.com or call +92 300 1234567, card 4111 1111 1111 1111"
        findings = redact.scan_text(text)
        kinds = {f["kind"] for f in findings}
        self.assertIn("email", kinds); self.assertIn("card-like-number", kinds)
        blob = json.dumps(findings)
        self.assertNotIn("jane.doe", blob); self.assertNotIn("4111 1111", blob)

    def test_non_luhn_number_not_card(self):
        findings = redact.scan_text("order 1234 5678 9012 3456")
        self.assertNotIn("card-like-number", {f["kind"] for f in findings})

    def test_cli_redact_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            src, out, regions = Path(d)/"s.ppm", Path(d)/"r.ppm", Path(d)/"r.json"
            src.write_bytes(make_ppm()); regions.write_text(json.dumps(
                [{"x": 0, "y": 0, "w": 2, "h": 2, "label": "email"}]))
            script = Path(__file__).resolve().parents[1] / "scripts" / "redact.py"
            proc = subprocess.run([sys.executable, str(script), "--input", str(src),
                                   "--regions", str(regions), "--out", str(out)],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            w, h, px = redact.read_ppm(out.read_bytes())
            self.assertEqual(tuple(px[0:3]), (0, 0, 0))
            proc = subprocess.run([sys.executable, str(script), "--input", str(src),
                                   "--regions", str(regions), "--out", str(src)],
                                  capture_output=True, text=True)
            self.assertNotEqual(proc.returncode, 0)

if __name__ == "__main__":
    unittest.main()
