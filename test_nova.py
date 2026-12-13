import unittest
from nova import plan

class PlannerTests(unittest.TestCase):
    def test_continuity(self):
        result = plan('Riza', 'Turkish', ['Walks', 'Talks'])
        self.assertEqual([s['id'] for s in result['scenes']], [1, 2])
        for scene in result['scenes']:
            self.assertIn('Riza', scene['prompt'])
            self.assertIn('Turkish', scene['prompt'])
    def test_invalid(self):
        for args in [('', 'voice', ['scene']), ('name', '', ['scene']), ('name', 'voice', []), ('name', 'voice', [' '])]:
            with self.assertRaises(ValueError):
                plan(*args)

if __name__ == '__main__':
    unittest.main()
