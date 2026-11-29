import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('catalog', Path(__file__).resolve().parents[1] / 'tools/localization/catalog.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


class UpdateSafety(unittest.TestCase):
    def row(self, text='floor {0} of {1}'):
        return dict(id='ui.FLOOR', source=text, source_sha256=c.digest(text), translation='tầng {0}/{1}', status='reviewed')

    def test_unchanged_review_survives(self):
        old = self.row()
        merged, report = c.merge([old], [self.row() | {'translation': '', 'status': 'untranslated'}])
        self.assertEqual(merged[0], old)
        self.assertEqual(report['retained'], ['ui.FLOOR'])

    def test_changed_source_retains_translation_and_history(self):
        old = self.row()
        merged, _ = c.merge([old], [self.row('level {0} of {1}')])
        self.assertEqual(merged[0]['translation'], old['translation'])
        self.assertEqual(merged[0]['status'], 'needs_review')
        self.assertEqual(merged[0]['history'], [old])

    def test_removal_retains_reviewed_translation(self):
        old = self.row()
        merged, report = c.merge([old], [])
        self.assertEqual(merged[0]['status'], 'obsolete')
        self.assertEqual(merged[0]['translation'], old['translation'])
        self.assertEqual(report['removed'], ['ui.FLOOR'])

    def test_placeholder_counts_include_repetition(self):
        self.assertNotEqual(c.Counter(c.TOKENS.findall('{0} {0}')), c.Counter(c.TOKENS.findall('{0}')))

    def test_removed_id_can_return_without_losing_review(self):
        old = self.row()
        removed, _ = c.merge([old], [])
        removed_again, _ = c.merge(removed, [])
        restored, _ = c.merge(removed_again, [self.row() | {'translation': '', 'status': 'untranslated'}])
        self.assertEqual(restored[0]['translation'], old['translation'])
        self.assertEqual(restored[0]['status'], 'reviewed')


if __name__ == '__main__': unittest.main()
