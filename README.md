# GameDay_stats

Repo: `william-arana/NFL_stats` (name kept on purpose; the site lives at https://nfl.thegameday.zone).

My fantasy football stats lab: NFL data from [nflverse](https://github.com/nflverse), refreshed automatically, for finding waiver-wire pickups on my own numbers instead of app news feeds.

**Site:** https://nfl.thegameday.zone/

## About this project

A personal, non-commercial hobby site, shared with a small group of friends and family who use it for their own fantasy leagues.

**Goals**
- Make fantasy decisions (waivers, start/sit, trades) from the numbers instead of app news feeds.
- Make the data easy to explore: every name and stat clickable, plain-language descriptions, and a Lab where anyone can build their own tables without writing code.
- Learn by building: the site is a test bed for working with sports data.

**Principles**
- **Non-commercial.** No ads, no paid features, no data resale.
- **Open data, credited.** Stats come from [nflverse](https://github.com/nflverse) (CC-BY 4.0), FTN charting via nflverse (CC-BY-SA 4.0) and expected fantasy points (xFP) from [ffopportunity](https://github.com/ffverse/ffopportunity) (CC-BY-SA 4.0), always credited on the site. FTN- and xFP-derived stats always stay free.
- **Read-only league access.** Fantasy league data (Sleeper; Yahoo once Yahoo approves API access) is only read, never changed. Each person connects only their own leagues.
- **Not official.** Not affiliated with or endorsed by the NFL, its teams, Sleeper, Yahoo or ESPN. No league or team logos, no official headshots.
- **Small and simple.** A static site (HTML + vanilla JS) on GitHub Pages; data refreshed by scheduled GitHub Actions.

| Page | What it does |
|---|---|
| [Home](https://nfl.thegameday.zone/) | Next kickoff, top waiver add, best D/ST stream, highest implied total, links to every page, live headlines + fantasy news + Sleeper trending adds. |
| [Guide](https://nfl.thegameday.zone/guide.html) | Every nflverse dataset and all ~1,500 columns, by dataset or stat category. Pick stats and copy the list. |
| [Rundown](https://nfl.thegameday.zone/articles.html) | Weekly articles for 67FFL: Tuesday recap (your week, "could you have known?" lineup hindsight, top performers, on-field injuries, around the league, grading of the preview) and Thursday preview (best lineup by our projection, close calls, waiver adds and streamers, buy low / sell high, needs and trade fits). Facts from `scripts/build_articles.py` (site data + Sleeper), prose by Claude (`ANTHROPIC_API_KEY` secret), workflow `articles.yml`. Latest two show as "This week" on Home. |
| Outlooks (player card) | Weekly 2–3 line outlook per player (67FFL rostered + top 300 QB/RB/WR/TE by our projection), written by Claude from a facts file only: every line cites facts and every number must appear in them. One checkable claim per player, graded after the games (privately). `scripts/build_outlooks.py`, workflow `outlooks.yml` (Wed night, Sonnet via Batch API) → `data/site/outlooks/<gsis_id>.json`, claims in `data/outlooks/`. |
| [Stats](https://nfl.thegameday.zone/stats.html) | Players (fantasy / receiving / rushing / passing, per game or totals, any week range, game logs, sort by up to 3 columns, Blend = rank on several columns at once), Teams (offense, defense & D/ST with rushing vs passing yards allowed, pass rush matchup), Defense vs position (points allowed by position + rush/pass yards, carries and yards per play allowed), Schedule & Vegas lines, Offense (`#offense/KC`: a team's QBs/RBs/WRs/TEs with fantasy points, snaps, targets, carries, red zone work and next week's matchup rank), Defenders, O-line, Kickers. A team-filtered Offense/Defenders/O-line tab links that team's card, its other units, and the opponent unit it faces next week. Teams rows expand (▸) into game-by-game rows. Cards: a player's team opens the team **offense card** (`?card=o:KC`: fantasy players, next opponent, efficiency, game log, O-line); opponents open the **D/ST card** (defenders list, pass rush, coverage, offense summary). |
| [Lab](https://nfl.thegameday.zone/lab.html) | Build your own tables in the browser: point-and-click pivots, a SQL editor (DuckDB), 10 waiver recipes (incl. RB and WR pickup checks with PFR, Next Gen, depth chart and injury data), charts, CSV export, saved queries. |
| [Waivers](https://nfl.thegameday.zone/waivers.html) | Free agents in the selected Sleeper league ranked by a waiver score (recent xFP, PPR, snap/touch trends, matchup), player search (name, team or position; includes rostered players), my roster with likeliest drops, D/ST streamers, and K streamers ranked by our kicker projection (team implied + spread + indoors + season avg). |
| [Compare](https://nfl.thegameday.zone/trade.html) | Two-sided comparison (trades and more): pick players/defenses from any league roster or search, then compare FP/g, last 3, our projection for next week (`data/site/proj.json`, built by `scripts/build_site_projection.py` in the update-data job), xFP, usage, weekly scores, rest-of-season schedule and news. Scoring toggle includes your Sleeper league's own scoring (Sleeper's weekly league points for rostered players, the league's rules applied to the box score for everyone else). Shareable link; "Copy for Claude" summary. |
| [Pressers](https://nfl.thegameday.zone/pressers.html) | Head-coach press conferences, all 32 teams, two per week (day after the game, first practice day): headline, summary, injury updates and per-player signals (topic, up/watch/down, tone, checkable claim, short quote), filterable by team/topic/player, plus a Players view. Captions from each team's video sitemap + Claude signals: `scripts/update_pressers.py`, workflows `pressers.yml` / `pressers-backfill.yml`. Player signals also show up (green up / red down / yellow watch) in each player card's News, from `data/site/presser_signals.json` (`scripts/build_presser_signals.py`). Raw transcripts live only in the private repo `NFL_stats-transcripts`. |

**Stat descriptions:** hover a dotted-underlined column name on Stats, Lab, Waivers and Trade for a short description (from the Guide's data dictionary, `data/catalog.json`, plus notes for stats the site calculates); click it to sort. Card tables sort on header click too. Lives in `assets/glossary.js` and `assets/tables.js`.

**Player & defense cards:** click any player or D/ST name (Waivers, Trade, Home trending, Stats opponents/teams) for weekly fantasy points, season stats, game log and news (`assets/cards.js`). News = the site's archive (`data/site/news/`, built by `scripts/update_player_news.py` 3× a day with the Sleeper job; grows all season) + the live per-player feeds from Sleeper (`api.sleeper.app/players/nfl/<id>/news`: RotoWire, FantasyPros, RotoBaller, newest 10) and ESPN (fantasy player news, newest ~8), both read straight from the browser.

## Leagues & theme

- Leagues live in `data/leagues.json` (Sleeper league id, team count, my roster id, and `viewers`: the teams offered in the **Team** picker, e.g. 67FFL · Just Win Baby). The picker switches every page; free agents get a green name and an **FA** tag on the Stats board.
- Yahoo leagues (`provider: "yahoo"`, waiting on Yahoo's API approval): each member signs in once with their own Yahoo account (*Connect Yahoo league* workflow; the token is stored encrypted in `data/private/`), and the roster job reads those leagues 3× a day into the same snapshot. Manager names aren't saved.
- Rosters: the browser asks Sleeper live; if that fails it uses the snapshot `.github/workflows/update-sleeper.yml` saves three times a day (`data/site/leagues.json`).
- The small arrow icon after a player's name opens Sleeper (copies the name for search; Sleeper has no per-player web page), the ESPN player page (`data/site/ids.json`), or a news search.
- Light mode is the default; the nav button switches to dark (remembered per browser).

## Data refresh

`.github/workflows/update-data.yml` runs `scripts/update_data.py`:

- **Monday** morning (~7:17 AM PT): Sunday's games in before Monday Night Football
- **Tuesday** morning: full refresh after Monday Night Football
- **Thursday** afternoon and **Sunday** morning: picks up new injury reports
- **Any time:** Actions tab → *Update data* → *Run workflow*

Each run commits the small site files in `data/site/` (the site redeploys itself) and uploads the big files to the **[data-latest release](https://github.com/william-arana/NFL_stats/releases/tag/data-latest)**:

- `master.xlsx`: every dataset as its own tab
- one CSV per dataset: `player_week`, `team_week`, `schedule`, `snap_counts`, `ff_opportunity`, `pfr_pass/rush/rec/def`, `ngs_passing/rushing/receiving`, `injuries`, `depth_charts`
- `player_game_all.csv`: all of the above on one sheet, one row per player per game. Columns are prefixed by source (`xfp_`, `snap_`, `pfr_pass_`…, `ngs_rec_`…, `inj_`, `game_` = team-side spread/implied total/weather, `team_` = team totals, `depth_now_` = current depth chart). Built by `scripts/build_player_game.py`.

### Excel hookup (Power Query)

Data → Get Data → From Web, then paste a file URL:

```
https://github.com/william-arana/NFL_stats/releases/download/data-latest/player_week.csv
```

Load it to a sheet. Each Tuesday, hit **Data → Refresh All**. Google Sheets: `=IMPORTDATA("<same url>")`.

## Lab tables

| Table | One row per | Notes |
|---|---|---|
| `players` | offensive player per game | box score + snap % + expected points (`xfp`, `xfp_diff`) + PFR pressure/contact stats |
| `teams` | team per game | offense, defense, D/ST points, pressures made/allowed, yards & EPA allowed |
| `schedule` | game | Vegas spread/total, implied totals, weather, rest |
| `games_long` | team per game | schedule flipped so every team has its own row: `team`, `opp`, `implied`, `opp_implied` |
| `meta` | — | `season`, `last_completed_week`, `next_week` |

## Repo layout

| Path | What it is |
|---|---|
| `index.html` | Home: hero with this week's quick hits, page cards, quick links, news rail |
| `guide.html`, `stats.html`, `lab.html`, `waivers.html` | Site pages |
| `scripts/update_news.py` | Hourly headlines (NFL.com, ESPN, PFT, CBS), RotoWire player news, Sleeper trending adds → `data/site/news.json` |
| `lab/recipes.sql` | Lab recipes. Add your own: a `-- @recipe id` line, `-- @title`, `-- @blurb`, then the SQL. |
| `lab/init.sql` | Views created when the Lab loads (`games_long`) |
| `assets/site.css` | Shared colors, fonts, nav |
| `data/site/` | Compact JSON the site reads: players, teams, schedule, defenders, meta + injuries, Sleeper rosters + id map |
| `assets/site.js` | Theme toggle, league picker, Sleeper roster lookups |
| `assets/cards.js` | Clickable player + defense cards (stats, game log, news) on every page |
| `assets/glossary.js` | Stat descriptions behind the underlined column names |
| `assets/tables.js` | Columns button (hide / reorder) for any `table[data-cols]`, pages and cards |
| `scripts/update_player_news.py` | Per-player / per-defense news archive → `data/site/news/*.json` |
| `trade.html` | Trade analyzer |
| `pressers.html` | Head-coach press conference signals |
| `scripts/update_sleeper.py` | Sleeper rosters → `data/site/leagues.json`, `sleeper_map.json` |
| `data/catalog.json` | Catalog behind the Guide |
| `scripts/update_data.py` | Weekly data pull → CSVs, master.xlsx, site JSON (incl. `kickers.json`, `def_week.json`, `oline.json` for the Defenders / O-line / Kickers tabs) |
| `scripts/build_catalog.py`, `fetch_live_columns.py`, `page_template.html` | Rebuild the Guide catalog |
| `home/` | The GameDay_stats homepage at thegameday.zone, plus forwarding for old NFL links (Cloudflare Worker); deployed by `deploy-home.yml` |
| `moved.html` | Receives saved browser settings from the old address |
| `worker/yahoo/` | Private, login-only "My Yahoo team" page (Cloudflare Worker); deployed by `deploy-yahoo-worker.yml` |

Run locally: `pip install -r requirements.txt && python scripts/update_data.py`, then `python -m http.server` and open http://localhost:8000.

## Roadmap

Plans, ideas and decisions are kept in a separate private repo.

1. ~~Map everything nflverse offers~~ (Guide)
2. ~~Weekly data pipeline + Stats board + Excel hookup~~
3. ~~Lab: in-browser pivots and stats (DuckDB)~~
4. ~~Sleeper league join → Waivers board~~
5. Models: D/ST pressure matchups, usage risers, expected vs. actual points; backtest weekly
6. Team news and press conference signals; Claude built into the site

Data: [nflverse](https://github.com/nflverse) (CC-BY 4.0 for most datasets; FTN charting CC-BY-SA 4.0, credit "FTN Data via nflverse"). Expected fantasy points (xFP): [ffopportunity](https://github.com/ffverse/ffopportunity) via nflverse (CC-BY-SA 4.0). Game lines (spread, total, implied totals): nfldata schedule via nflverse. Player status (IR/PUP, team): Sleeper's public API. Snap counts, pressures and coverage come from Pro Football Reference and tracking stats from NFL Next Gen Stats, via nflverse; those belong to their owners.

**Our projection** (`scripts/projection_v0.py`, `data/model/model_v0.json`) is built only from the data above plus head-coach injury statements from our own presser summaries; the rest-of-season number also zeroes players whose stored news headlines (Sleeper and ESPN feeds) say they're out for the season. It uses no Sleeper, ESPN or other outside projections; those are only logged privately to grade ours against. D/ST points follow the leagues' Sleeper D/ST scoring (sack 1, INT 2, fumble recovery 2, forced fumble 1, TD 6, safety 2, blocked kick 2, points-allowed tiers).
