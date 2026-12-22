import unittest

from result import defending_result


class ChaseResult(unittest.TestCase):
    def test_scores_level(self):
        self.assertEqual(defending_result("India", 151, 150), "Match tied!")
        self.assertEqual(defending_result("Australia", 1, 0), "Match tied!")

    def test_run_margin_excludes_winning_run(self):
        self.assertEqual(defending_result("India", 151, 149), "India Won the Match by 1 Run!")
        self.assertEqual(defending_result("Australia", 151, 140), "Australia Won the Match by 10 Runs!")
