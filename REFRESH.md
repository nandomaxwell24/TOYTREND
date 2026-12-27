# Daily refresh
This repository is public: never commit names, contacts at the user's company, buyer
conversations, private links or business plans. The page address is in the scheduled task.

1. Run `python3 -m radar.build --refresh`. If it says most requests failed, stop and report that.
2. The goal: spot brands early enough to become their distributor (EU, UK, USA, Israel,
   worldwide) before anyone else. Prefer small owners who use distributors, have growing demand
   and no named partner in those markets. Cover every toy type, not only collectibles and plush: games, trading cards, building sets,
   crafts, preschool, audio, dolls, action figures, vehicles, outdoor and licences. On Mondays,
   search first for the types with the fewest brands. Update `data/market.json` when newer
   sales figures are out. Search trade news since the last refresh (on Mondays, the whole past week) for new toys, collectibles and licences, and for
   changes to listed brands (distributor named, sales falling, shortages, recalls).
3. Edit `data/brands.py` only with facts from a source you can link. Rights are listed as EU, UK, USA, Israel, rest of world. Unknown rights stay
   `unknown`. Every new brand also needs a query in `data/queries.json`. Set `RESEARCHED`
   in `radar/build.py` to today only if every listed brand was rechecked.
4. Run `python3 -m radar.build --refresh` again if brands were added, then
   `python3 -m unittest discover -s tests`. Do not publish if tests fail.
5. Republish `dist/index.html` to the page named in the scheduled task, using its live version as base_version.
   Never create a second page and never change who can see it.
6. Commit and push to the default branch, including `data/calls.jsonl`.
7. Near 27 March, 27 June and 27 December 2027, compare the first calls in
   `data/calls.jsonl` with what happened, and report hits and misses honestly.
8. Report as the scheduled task says: a summary on Mondays, one or two lines on other days.
   `data/calls.jsonl` logs calls once a week on purpose, so daily runs do not add to it.
