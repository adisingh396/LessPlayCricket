# India vs Australia

Play a ball at a time or simulate a full T20I, ODI or Test. Python 3.10 or later is enough. The simulator uses only the standard library.

## Play

Run `python main.py` and choose interactive mode. If India wins the toss, choose whether to bat or bowl. Press Enter to accept an automatic selection for an opener, bowler or delivery.

| At the crease | In the field |
| --- | --- |
| Choose 0 to defend or 1, 2, 3, 4, 6 to attempt a shot. | Choose a bowler at the start of an over, then select 1, 2, 3, 4 or 6 for each delivery. |
| Type s to open the live scorecard. | Type s to check the chase or bowling figures. |

A scorecard request or invalid choice leaves the current ball unplayed. The final scorecard opens in your browser. Expand **Over by over** to see each delivery and the running score.

## Replay a match

```sh
python main.py --simulate t20i --seed 8 --html match.html > match.json
python main.py --simulate odi --seed 42
python main.py --simulate test --seed 19 --debug > test-match.json
```

The same seed and Python version reproduce a match. Simulation prints JSON to stdout and sends optional debug traces to stderr. The HTML file works offline. Each innings records its batting order, bowling figures, target, declaration and deliveries. Delivery numbers start at 1. In an overs total, 16.2 means 98 legal deliveries.

## Rules and limits

T20I and ODI bowlers can bowl up to four and ten overs respectively. A level score at the end of a chase is a tie. Test matches support declarations and innings victories. There is no five-day draw rule, weather, extras, follow-on or super over. Player lives and momentum affect shot outcomes.

Run `python -m unittest test_match` to check scoring, input, exports and repeatability.
