# Handoff, 2026-10-08 evening

Where the project stands, what to do next, and how to operate it. No secrets here. `docs/PLAN.md` is the long plan,
`docs/RUNBOOK.md` the day-to-day commands, `docs/MODULES.md` the module map.

## Live state

- **One container** on the NAS, `rewards-farmer-home-1`: default (the brother), second (the owner) and third (the owner's
  mother), each with a daily loop and a search loop, plus the control interface. All on the home connection (a clean
  Verizon residential address); the old VPN exit was a flagged data-centre address, so the `vpn` container was removed on 10-08.
- **Typing and mouse personalization are always on.** There are no switches for them. `src/gate.py` stops an account that
  has no recorded profile (or whose stored score is above 0.70) and tells its owner once a week.
- **Switches left** (all off): `chains` (searching in tangents; opening result pages is off because it exhausted memory),
  `query_sessions`. Each is to be deleted once it has run cleanly on a real account.
- **Run times:** each account searches in its own favoured times of the day (always on). The planner keeps one account's
  runs 45 minutes (relaxing to 30, 15, 0 only if the day is full) from every other account's planned runs, read from the
  whole plan file; the loops take turns drawing (`schedule_plan.planning`) because they all start a new day at the same
  instant. (Two bugs there were found and fixed on 10-09: loops drawing simultaneously, and each loop only knowing its
  own account.) The daily runs are planned separately and can still land fairly close to each other.
- **Pacing:** a working day fills the whole search quota (minimum fraction 1.0, since 10-08). No light days
  (`REWARDS_REST_DAY_CHANCE=0`). A new account claims every reward from day one (daily set, Explore, misc cards, quests,
  bonus) and only its searching ramps up over 7 days (30% rising to a full day). On some days an account leaves one or two
  Explore cards alone (a "lazy day", `pacing.lazy_card_skipped`), as a person skips the ones that need a search to credit.
- **Notifications:** ONE Discord channel (`NOTIFY_URL`, the owner's). Messages are coloured embeds with a sign per kind and
  the account named in the title. A weekly note (Sundays after 18:00) and a "redeem now" reminder at every 6,200 lifetime
  points come from `src/weekly.py`. The brother's old separate webhook is unused.
- **No snapshots, no backups** (the owner's decision, 10-08): the brake and git history cover mistakes. Details of a failure
  or a quest go to the log.
- **Memory limit:** 2 GB per container.

## Operating it

```
bash scripts/ctl.sh status            accounts, brake, browsers running, today's runs, health
bash scripts/ctl.sh tasks [days]      which tasks work, which are failing now
bash scripts/ctl.sh settings          what is on and how it is set (no secrets)
bash scripts/ctl.sh runs [days] | logs [name [lines]]
bash scripts/ctl.sh pause [account] [why] | resume [account]
bash scripts/deploy.sh [ref]          deploy committed code between runs (refuses mid-run; rolls back with a tag)
```

## Do next, in order

1. Check the day's runs: `ctl.sh status`, `ctl.sh tasks`, `ctl.sh runs`. (10-09: all three accounts' daily runs worked, including
   the mother's first bot run. Quest "Get started": the owner's and the mother's are 6/7, only "Search for 7 days" is left;
   the owner's daily-set streak is 6/7, so Gold's two level-up activities should finish about 10-10/10-11.)
2. ~~Visual search~~ **Resolved 10-09:** the Visual Search Streak tile is padlocked ("How to activate") even on the brother's Gold
   account, so it cannot be earned for now; the bot skips it quietly (`complete_visual_search`). Two real bugs were fixed on
   the way: the Streaks section is folded shut on some pages, hiding its buttons (`open_streaks_section`), and a "Nice work,
   you've completed the quest" pop-up covers the dashboard and blocks clicks (`close_celebration`, called from
   `switch_to_earn_page`). If Microsoft unlocks the tile its label will lose "How to activate" and the task will run.
3. Third's calibration scored typing 0.64 / mouse 0.68 from one short sitting. Have her record again on another day
   (`python src/calibrate.py third`, with the clearer screens), re-score, and copy the profile over only if it is at least as
   good. Until a bot run of hers succeeds, her daily set and search are done by hand.
4. **The one-time "Get started with Rewards" quest (+1,320 points, new accounts, first 30 days).** Seven tasks. Done by
   the bot now (`rewards_tasks.work_onboarding`, allowed during the ramp): browse Earn, learn the level, explore the
   dashboard (opens the six "+5" sections), plus the plain search and daily set. On 10-08 the owner's account went 2/7 to
   5/7. **Open:** "Set a Rewards goal": the control is a react-aria switch ("Set as your Rewards goal") on a gift card's
   page (`/redeem/sku/000800000064`, Amazon); clicking it (Selenium, ActionChains, JS, keyboard) changes nothing and fires
   no network call, so the bot cannot tick it. The owner can tick it by hand in ten seconds (Redeem, Amazon gift card,
   switch on), which finishes that task; the last task, "Search for 7 days", then completes by itself and pays +1,320.
   The mother's account has the same quest: she needs the same one-off tick. `REWARDS_ONLY_STEPS=Quests` runs just that
   step by hand (wrap `src/main.py` in `footprint.virtual_display()`; see the log lines `Get-started task`).
5. Read the level targets from the dashboard ("Progress towards Silver, points to go") instead of `REWARDS_LEVEL_TARGETS`.
6. Build the weekly Discord summary and the redemption reminder (6,200 points).
7. Housekeeping: stale rollback copies on the NAS, the old `snapshots` and `backups` folders and the BACKUP_* lines in the
   NAS `.env`, the old backup token (the `rewards-backups` repository was deleted by the owner on 10-10), the upstream page fixes,
   GitHub Actions on the fork, third's Discord webhook.

## Longer term (the owner's goals)

Reach Gold on every account; keep perfecting how natural the behavior is; keep the home IP clean; scale to more accounts
(each with its own clean connection, accounts created by the owner) only after the three have run cleanly for about a month.

## External validation (10-09, public pages, throwaway profiles, the real browser and the real mouse/typing code)

- **Behavior: clean for all three recorded profiles.** deviceandbrowserinfo.com's interactions test (a demo login form that
  says to use random values): `suspiciousClientSideBehavior`, `superHumanSpeed`, `hasCDPMouseLeak`,
  `hasAutomationFrameworkStackTrace` all false for default, second and third. Our own 0.53 score is a separate, in-house
  check; this is the outside one. (incolumitas.com's behavioral score could not be used: its scoring backend returned 502.)
- **Browser: two tells found.** (1) `hasInconsistentTimingResolution`: caused by `--use-gl=angle`; removed on 10-09
  (WebGL still present, same SwiftShader renderer). (2) `isAutomatedWithCDP` (and sometimes `...InWebWorker`): the browser
  is driven through the DevTools protocol; it stayed under every launch variant tried (no BiDi, console patch). A console
  patch hid the check page's verdict entirely, which proves nothing, and was not shipped. Real fixes need a different driver
  or a patched msedgedriver; not done, and whether Microsoft acts on it is unknown (the brother's account has run since 09-01).
- Also seen: WebGL renderer is SwiftShader (no GPU on the NAS); `performance.memory` and a couple of properties differ from
  a desktop Chrome (incolumitas `CHR_MEMORY`). Faking a GPU name would add inconsistencies, so it is left alone.
- Re-run any time: the probe scripts were throwaway; the pattern is `browser.build_options` with a temp profile, a page, and
  reading its JSON. `src/fingerprint_probe.py` is the in-repo version for identity checks.

## Decisions waiting for the owner

- Third lives in the same home as the others, so the Ashburn VPN exit is the odd one out. Moving her to the home connection
  would remove the `vpn` container (one container in all). Not decided.
- The gift-card vendor (`redeem.rewardlink.com`) challenges the home IP but not mobile data; no public list shows the IP.
  Redeem on mobile data. Not a reason to stop, and not proof of anything about the bot.
- **Device-Specific Cellular Redemption Mapping:**
  - `default`: Armaan's Phone (Bing App, Cellular LTE/5G, Wi-Fi OFF)
  - `second`: Brother's Phone Number (Web SMS verification, Cellular LTE/5G, Wi-Fi OFF)
  - `third`: Mom's Phone (Bing App, Cellular LTE/5G, Wi-Fi OFF)
  - `fourth`: Dad's Phone (Bing App, Cellular LTE/5G, Wi-Fi OFF)
  *Rationale*: Maps each family member's account to their respective physical mobile device over independent cellular IP pools during SMS 2FA and gift-card claiming, avoiding device fingerprint and IP correlation.

## Rules that came out of the work

- Never chain tests, commit and push with `;`, and never pipe the test run into `tail` (it hides a failure): write the
  output to a file, check the exit code, then commit. Never kill containers by a filter with `-q --format`.
- Personalization is the only path: no generic fallback, no toggle that can be wrong.
- Stop on any sign of trouble (`safety.py`); recommend, then wait for the owner on anything about an account.

## Redemption log

- **Custom Amazon Redemption Rate:** Microsoft Rewards supports custom dollar-amount Amazon Gift Card redemptions at **1,300 points per $1** with a **$5 minimum (6,500 points)**—no need to wait for fixed $5/$10 tiers once above 6,500 pts.
- `2026-12-13`: `default` (`ayaan.yadav@outlook.com`, Armaan's Phone) — **Redeemed** ($15 Amazon Gift Card: $10 + $5, 19,500 pts); **unclaimed** (still needs to be claimed via RewardLink over cellular data).
- `2026-12-13`: `third` (`gal.axygamer28000@gmail.com`, Mom's Phone) — **Redeemed** ($17 Amazon Gift Card, 22,100 pts); **unclaimed** (still needs to be claimed via RewardLink over cellular data).
- `2026-12-13`: `fourth` (`g.alaxy.gamer28000@gmail.com`, Dad's Phone) — **Redeemed** ($12 Amazon Gift Card, 15,600 pts); **unclaimed** (still needs to be claimed via RewardLink over cellular data).
