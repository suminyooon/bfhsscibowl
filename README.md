# BFHS Science Bowl Power Rankings

Live site: https://suminyooon.github.io/bfhsscibowl/

Ratings for Benjamin Franklin High School players from isobowl.com premier tournaments, the Rice x Berkeley Invitational (scibowl.live) and the team scrim doc. `data.json` and `history.json` are refreshed every Sunday at 4:30pm Eastern by a GitHub Action.

- `update/config.json`: the roster (isobowl account ids and the names used on scoresheets and in the scrim doc).
- `update/inperson/`: Rice and the scrim-doc days, as per-player counts.
- `scrimdoc.json`: the doc's per-day points, shown on player pages.
- `teams.json`: the team roster for the Teams tab.

## Scrim doc

`doc/build_inputs.py` builds `update/inperson/` from Rice (`doc/rice/`) and the scrim days listed in it;
`doc/parse_buzz.py` reads the buzz-point tags from an export of the scrim doc into `doc/buzzpoints.json`.
New scrim days are added from the live doc each Sunday before the 4:30pm update.
