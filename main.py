import argparse
import random
import sys
from pathlib import Path
from contextlib import redirect_stdout
# main.py
import webbrowser
from match_state import MatchState
from helpers import perform_toss, perform_silent_toss, export_match_to_json
from game_engine import CricketMatchEngine
from html_generator import generate_html_scorecard

def select_play_mode() -> bool:
    """Prompts user to choose game mode: Interactive or Fast Sim."""
    while True:
        try:
            print("Select Mode:")
            print("1. Interactive Play Mode")
            print("2. Fast Simulation Mode (JSON Scorecard Output)")
            mode = int(input(">> "))
            if mode in [1, 2]:
                return (mode == 2)
        except ValueError: pass

def select_debug_mode() -> bool:
    while True:
        choice = input("Enable debug trace for simulations? (y/n): ").strip().lower()
        if choice in {"y", "yes"}:
            return True
        if choice in {"n", "no"}:
            return False

def select_match_type() -> str:
    while True:
        try:
            choice = int(input("Select Match Type:\n1. Test\n2. ODI\n3. T20I\n>> "))
            if choice in {1: 'test', 2: 'odi', 3: 't20i'}: return {1: 'test', 2: 'odi', 3: 't20i'}[choice]
        except ValueError: pass

def run_test_match(state, engine, is_ind_bat_first):
    team_a, team_b = ("India", "Australia") if is_ind_bat_first else ("Australia", "India")

    score_a1 = engine.play_innings(team_a, team_b, innings_num=1)
    if not state.sim_mode:
        input(f"\n{team_a} 1st Innings: {score_a1}. Press Enter...")

    score_b1 = engine.play_innings(team_b, team_a, innings_num=2, base_lead=score_a1)
    
    lead_a = score_a1 - score_b1
    state.refresh_players()
    
    score_a2 = engine.play_innings(team_a, team_b, innings_num=3, base_lead=lead_a)
    
    total_lead = score_a2 + lead_a
    if total_lead < 0:
        return f"{team_b} won by an innings and {-total_lead} run{'s' if total_lead != -1 else ''}"

    target = total_lead + 1
    score_b2 = engine.play_innings(team_b, team_a, innings_num=4, target=target)
    
    return chase_result(team_a, team_b, target, score_b2, state.wickets)


def chase_result(defender, chasing, target, score, wickets):
    if score == target - 1:
        return "Match tied"
    if score >= target:
        margin = 10 - wickets
        return f"{chasing} won by {margin} wicket{'s' if margin != 1 else ''}"
    margin = target - 1 - score
    return f"{defender} won by {margin} run{'s' if margin != 1 else ''}"


def run_limited_overs(state, engine, is_ind_bat_first):
    t1, t2 = ("India", "Australia") if is_ind_bat_first else ("Australia", "India")
    score1 = engine.play_innings(t1, t2)
    if not state.sim_mode:
        input(f"\nTarget: {score1 + 1}. Press Enter to begin chase...")
    score2 = engine.play_innings(t2, t1, target=score1 + 1)
    
    return chase_result(t1, t2, score1 + 1, score2, state.wickets)


def play(match_type, simulate=True, debug=False):
    state = MatchState(match_type)
    state.sim_mode = simulate
    state.debug_mode = debug
    india_first, state.toss = perform_silent_toss() if simulate else perform_toss()
    if not simulate:
        print(state.toss)
        input("Press Enter to begin...")
    run = run_test_match if match_type == "test" else run_limited_overs
    return state, run(state, CricketMatchEngine(state), india_first)


def main():
    parser = argparse.ArgumentParser(description="India vs Australia")
    parser.add_argument("--simulate", choices=["t20i", "odi", "test"],
                        help="skip menus and write JSON to stdout")
    parser.add_argument("--seed", type=int, help="replay a simulated match")
    parser.add_argument("--html", type=Path, help="save a standalone scorecard")
    parser.add_argument("--debug", action="store_true", help="trace deliveries on stderr")
    args = parser.parse_args()
    if args.seed is not None:
        random.seed(args.seed)
    simulate = bool(args.simulate) or select_play_mode()
    match_type = args.simulate or select_match_type()
    debug = args.debug or (simulate and not args.simulate and select_debug_mode())
    if simulate:
        with redirect_stdout(sys.stderr):
            state, result = play(match_type, True, debug)
        print(export_match_to_json(state, result))
    else:
        state, result = play(match_type, False)
        print(result)
    if args.html or not simulate:
        path = generate_html_scorecard(state, match_ended=True, result_text=result,
                                       output=args.html or "scorecard.html")
        if not simulate:
            webbrowser.open(Path(path).as_uri())


if __name__ == "__main__":
    main()
