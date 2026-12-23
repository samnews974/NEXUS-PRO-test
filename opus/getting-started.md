# Set up Claude Opus 5.6 from zero (Part 3 of the article)

**Step 1: Get access.** Opus 5.6 is on every paid Claude plan.

**Step 2: Install Claude Code.**
```bash
curl -fsSL https://claude.ai/install.sh | bash
```
Clone this repo (or copy it into a folder called `trading-desk`), open a terminal in it and type `claude`.
Then type `/model` and pick **Claude Opus 5.6**. `CLAUDE.md` and the deny rules in `.claude/settings.json` are already in place.

**Step 3: Pick the effort by the job** (`/effort`).

| Effort | Score* | Use it for |
|---|---|---|
| medium | 59 | DEFAULT: research & writing code |
| high | 61 | the Skeptic |
| xhigh | 62 | the Coach's weekly review |
| max | 65 | the monthly deep hunt |
| ultracode | – | xhigh + big builds, split across many agents in parallel |

\* Artificial Analysis Intelligence Index v5.1, as quoted in the article.

**Step 4: Six habits that unlock Opus 5.6.**

| Habit | Meaning |
|---|---|
| FULL JOB + A CHECK | give it the whole task & a way to verify its result |
| GIVE IT A NUMBER | "beat a t-stat of 3", not "find something good" |
| GIVE IT A CLOCK | say how long it has & that nobody will answer questions |
| PLAN FIRST | "before you start, tell me your plan in 2 sentences" |
| CAP THE ROUNDS | "two rounds of review max" |
| SET THE TESTING | say how much testing you want. it tests a lot by default |

**Step 5: Desk rules.** See [CLAUDE.md](../CLAUDE.md). Memory lives in [playbook.md](../playbook.md) (rules that survived) and [lessons.md](../lessons.md) (what went wrong).

**Step 6: The wall.** [.claude/settings.json](../.claude/settings.json) denies reading `.env` and `secrets/` and editing `risk/`. A prompt is a request. A deny rule is a wall.

## Four rules the desk runs on
1. The AI never predicts prices: Opus writes RULES. Plain code tests them on raw price data.
2. The final exam is data it has never seen: only November 2026 onward counts as the exam.
3. No live keys, ever: research folders & paper accounts only.
4. Claude thinks. Code trades.
