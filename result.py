def defending_result(team, target, score):
    """Report a completed chase that fell short of the winning target."""
    margin = target - 1 - score
    if margin == 0:
        return "Match tied!"
    unit = "Run" if margin == 1 else "Runs"
    return f"{team} Won the Match by {margin} {unit}!"
