# bnty_0828 — College football QB passing-yard projections (Sat 2026-12-12)

DAiL bounty `bnty_0828`: pick 3 games from the Dec 12, 2026 slate (Army–Navy +
FCS playoff quarterfinals), name one QB per game with a passing-yards projection
and a range no wider than 40%. Pays if the actual yards land inside the stated
range in **at least 2 of 3** games. A named player who did not play fails that game.

## Picks (filed pre-kickoff, see `predictions.json` → `filed_at_utc`)

| Game | QB | Point | Range | Kickoff (UTC) |
|---|---|---|---|---|
| Army vs Navy | Jackson Gutierrez (Navy) | 112 | [89, 133] | 2026-12-12T20:00Z |
| Youngstown State at South Dakota State | Beau Brungard (YSU) | 263 | [210, 315] | 2026-12-12T17:00Z |
| Austin Peay at Stephen F. Austin | Gavin Rutherford (SFA) | 258 | [206, 309] | 2026-12-12T20:00Z |

## Interpretation of "range no wider than 40%"

Range width ≤ 40% of the point projection (e.g. 200 → [160, 240]).
`width = high − low ≤ 0.40 × point`, enforced by an assert in `predict.py`
and by `test_predict.py`.

## Methodology

- **Point projection** = season mean of the QB's documented starts, rounded half-up.
- **Range** = `[floor(0.8·mean), floor(0.8·mean) + floor(0.4·mean)]` — guarantees
  width ≤ 40% of the point for every input.
- **Starter selection**: only QBs with documented game logs were named; a player
  who did not play fails that game, so depth-chart guesses were avoided.
  - Gutierrez is Navy's only QB with passing lines in the 2026 wiki data (5 games,
    Sep 12–Oct 17; the Oct 10 "Baylor Hayes 268 yd" line belongs to *Tulsa*, per
    the Navy team page's game-summary stats table). Navy's run-heavy option keeps
    his volume tight (95–140 yd in all 5 games).
  - Brungard started all 12 YSU games including the Dec 5 playoff win (most recent
    data of any pick).
  - Rutherford is SFA's starter in all 4 documented games.
- **Data**: Wikipedia team-season pages (game summaries), extracted to
  `data/qb_games.csv` — shipped in this repo so verification needs no API keys.
  Army–Navy kickoff from the ESPN schedule API (event 401862844); FCS quarterfinal
  kickoffs from the home/away team wiki schedule entries (SDSU 11:00 a.m. CT =
  YSU 12:00 p.m. ET; SFA 2:00 p.m. CT on both sides).

## Reproduce

```sh
python3 predict.py                      # regenerates predictions.json, prints it
python3 -m pytest test_predict.py -q    # range-width, pre-kickoff, hand-checked math
```

Stdlib only (plus pytest for tests). No network access required.
