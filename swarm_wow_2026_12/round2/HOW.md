# How a round 2 session works

One session runs one group from `TOPICS.md`: 8 hunters, then 4 skeptics, then you judge.

1. Read `../BRIEF.md` and your group in `TOPICS.md`. Make a work folder in your scratchpad and use it as
   `WOW_WORK` for `../tools.py`. Install missing Python packages with pip.
2. Start all 8 hunters together with the Agent tool, in the background, one topic each. Give each its topic line, the brief,
   its folder `$WOW_WORK/h/<key>/` and about 30 minutes. Each returns at most 3 leads in the form at the end of the brief.
3. As soon as two hunters have finished, start a skeptic on their leads, so 4 skeptics in all. A skeptic
   fetches the raw data again, re-derives the key number with its own code, tests the boring
   explanations, and searches for earlier claims: arXiv full text up to today, Zenodo records and the
   files inside them, public GitHub projects, VizieR, the specialist lists. Verdict: survives,
   weakened, refuted, already_known or could_not_check. "Survives" needs a reproduced number.
4. Open the raw data yourself for the best two or three and check the key number.
5. Write `results_<group>/RESULTS.md`: survivors first, one short plain paragraph each, then the
   refuted and known ones with the reason, then one line per topic on what was searched, so that
   empty results count. Commit and push to your own branch only. Save something every 30 minutes.

What went wrong in round 1, so avoid it:
- **Approval prompts stall everything, and the owner is out.** Write long output to a file in your own work
  folder and read it there. Never read from `/root/.claude/.../tool-results/`: that asks for approval.
  No connector tools (`mcp__...`) and no Workflow tool. If an approval still appears, do not wait for it
  and do not try another way to do the same thing: note the check as not done and go on.
- **An offline archive is a failed check, never "not found".** VizieR's mirror answers with a normal-looking page
  when its database is down; `tools.py` now raises an error for that. `vizier_cone` can name catalogues that
  hold no match: confirm with `vizier_rows`.
- **The Gaia archive stops at exactly 50,000 rows** and is often busy. Split big queries.
- **Many finds were already on Zenodo or GitHub**, some only days old. Search there before you spend time on a lead.
