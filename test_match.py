import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from main import CricketMatchEngine, MatchState, chase_result, play, run_test_match
from helpers import export_match_to_json, perform_toss


class MatchTests(unittest.TestCase):
    def test_scores_reconcile(self):
        for fmt in ("t20i", "odi", "test"):
            for seed in range(20):
                with self.subTest(fmt=fmt, seed=seed):
                    random.seed(seed)
                    state, result = play(fmt)
                    data = json.loads(export_match_to_json(state, result))
                    self.assertIn(len(data["innings_history"]), (3, 4) if fmt == "test" else (2,))
                    for inn in data["innings_history"]:
                        balls = inn["deliveries"]
                        batting = inn["batting_scorecard"].values()
                        bowling = inn["bowling_scorecard"].values()
                        self.assertEqual(sum(b["balls_faced"] for b in batting), len(balls))
                        self.assertEqual(sum(b["runs"] for b in batting), inn["total_runs"])
                        self.assertEqual(sum(b["runs_conceded"] for b in bowling), inn["total_runs"])
                        self.assertEqual(sum(b["wickets"] for b in bowling), inn["total_wickets"])
                        self.assertEqual(sum(b["outcome"] == "W" for b in balls), inn["total_wickets"])
                        self.assertEqual(sum(int(b["overs"].split(".")[0])*6 + int(b["overs"][-1])
                                             for b in bowling), len(balls))
                        self.assertEqual(balls[-1]["score"], inn["total_runs"])
                        self.assertEqual(inn["overs_played"], "%d.%d" % divmod(len(balls), 6))
                        if inn["target"]:
                            self.assertTrue(all(b["score"] < inn["target"] for b in balls[:-1]))
                        for i in range(6, len(balls), 6):
                            self.assertNotEqual(balls[i]["bowler"], balls[i-1]["bowler"])
                        if fmt != "test":
                            limit = 4 if fmt == "t20i" else 10
                            self.assertTrue(all(float(b["overs"]) <= limit for b in bowling))

    def test_fourth_innings_can_have_a_target_of_one(self):
        from unittest.mock import Mock
        state = MatchState("test")
        state.sim_mode = True
        engine = Mock()
        engine.play_innings.side_effect = [100, 200, 100, 0]
        self.assertEqual(run_test_match(state, engine, True), "Match tied")
        self.assertEqual(engine.play_innings.call_args.kwargs["target"], 1)

    def test_margins(self):
        self.assertEqual(chase_result("A", "B", 121, 120, 10), "Match tied")
        self.assertEqual(chase_result("A", "B", 121, 119, 10), "A won by 1 run")
        self.assertEqual(chase_result("A", "B", 121, 124, 9), "B won by 1 wicket")

    def test_australia_can_win_the_toss(self):
        with patch("helpers.random.choice", side_effect=["Australia", True]):
            self.assertFalse(perform_toss()[0])

    def test_scorecard_and_invalid_inputs_do_not_use_a_ball(self):
        state = MatchState("odi")
        with patch("builtins.input", side_effect=["s", "s", "5", "0"]), \
             patch("html_generator.generate_html_scorecard", return_value="scorecard.html"), \
             patch("webbrowser.open") as browser:
            self.assertEqual(CricketMatchEngine(state).read_action(True, "India", None), "0")
            self.assertEqual(browser.call_count, 2)
            self.assertEqual(state.balls_played, 0)

    def test_replay_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            cmd = [sys.executable, "-B", str(Path(__file__).resolve().with_name("main.py")),
                   "--simulate", "t20i", "--seed", "8"]
            one = subprocess.check_output(cmd, cwd=tmp)
            two = subprocess.check_output(cmd + ["--html", "report.html"], cwd=tmp)
            self.assertEqual(one, two)
            report = (Path(tmp) / "report.html").read_text(encoding="utf-8")
            self.assertIn(json.loads(one)["final_result"], report)
            self.assertEqual(report.count("Over by over"), 2)
            self.assertFalse((Path(tmp) / "highlights.txt").exists())
