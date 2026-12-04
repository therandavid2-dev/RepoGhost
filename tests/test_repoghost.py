import unittest
from datetime import datetime, timezone
from repoghost import analyze, repository

class Tests(unittest.TestCase):
    def test_url(self):
        self.assertEqual(repository('https://github.com/test/repo.git'), 'test/repo')
    def test_invalid(self):
        with self.assertRaises(ValueError):
            repository('https://example.com/test/repo')
    def test_health(self):
        meta = {'full_name':'test/repo','pushed_at':'2020-01-01T00:00:00Z','license':None,'archived':True}
        report = analyze(meta,[{'name':'README.md'},{'name':'package.json'}],datetime(2026,1,1,tzinfo=timezone.utc))
        self.assertEqual(report['health_score'],25)
        self.assertEqual(report['dependency_files'],['package.json'])
        self.assertEqual(len(report['recovery_plan']),4)
