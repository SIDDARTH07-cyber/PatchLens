import unittest

from patchlens.review import render_markdown, review_diff


class ReviewDiffTests(unittest.TestCase):
    def test_reports_added_eval_with_correct_line(self):
        diff = "@@ -4,0 +5,2 @@\n+value = eval(user_input)\n+print(value)"
        findings = review_diff(diff)
        self.assertEqual([(f.rule, f.line) for f in findings], [("SEC001", 5), ("DBG001", 6)])

    def test_ignores_removed_lines(self):
        findings = review_diff("@@ -1 +1,0 @@\n-eval(data)")
        self.assertEqual(findings, [])

    def test_detects_bare_except_and_todo(self):
        diff = "@@ -0,0 +1,2 @@\n+except:\n+# TODO: handle timeout"
        self.assertEqual({f.rule for f in review_diff(diff)}, {"BUG001", "TODO001"})

    def test_empty_report_is_explicit_about_limitations(self):
        report = render_markdown([])
        self.assertIn("not proof", report)


if __name__ == "__main__":
    unittest.main()
