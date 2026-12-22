import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import form_plan

HTML = (Path(__file__).resolve().parents[1] / "examples" / "sample-form.html").read_text()

class FormPlanTests(unittest.TestCase):
    def setUp(self):
        self.fields, self.forms = form_plan.parse_html(HTML)

    def test_fields_labels_and_required(self):
        by_name = {f["name"]: f for f in self.fields}
        self.assertEqual(by_name["full_name"]["label"], "Full name")
        self.assertTrue(by_name["email"]["required"])
        self.assertEqual(self.forms[0]["action"], "/apply")
        self.assertNotIn("submit", by_name)

    def test_sensitivity_classes(self):
        plan = form_plan.build_plan(self.fields, {})
        by_name = {f["name"]: f for f in plan["fields"]}
        self.assertEqual(by_name["password"]["sensitivity"], "human-only")
        self.assertEqual(by_name["email"]["sensitivity"], "approval")
        self.assertEqual(by_name["full_name"]["sensitivity"], "normal")

    def test_sensitive_value_refused_and_redacted(self):
        plan = form_plan.build_plan(self.fields, {"password": "hunter2secret"})
        self.assertEqual(plan["refused_sensitive_values"], ["password"])
        self.assertNotIn("hunter2secret", json.dumps(plan) + form_plan.to_markdown(plan))

    def test_mapping_and_missing_required(self):
        plan = form_plan.build_plan(self.fields,
                                    {"full_name": "Huraiz", "extra_key": "x"})
        self.assertIn("email", plan["missing_required"])
        self.assertIn("consent", plan["missing_required"])
        self.assertNotIn("password", plan["missing_required"])  # human-only, not "missing"
        self.assertEqual(plan["unused_values"], ["extra_key"])
        self.assertIn("PLAN ONLY", plan["status"])

    def test_payment_field_human_only(self):
        fields = [{"name": "card_number", "type": "text", "label": "Card number", "required": True}]
        self.assertEqual(form_plan.build_plan(fields)["fields"][0]["sensitivity"], "human-only")

    def test_cli(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "form_plan.py"
        sample = Path(__file__).resolve().parents[1] / "examples" / "sample-form.html"
        values = Path(__file__).resolve().parents[1] / "examples" / "values.json"
        proc = subprocess.run([sys.executable, str(script), "--html", str(sample),
                               "--values", str(values)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("human-only", proc.stdout)
        self.assertIn("nothing filled or submitted", proc.stdout)

if __name__ == "__main__":
    unittest.main()
