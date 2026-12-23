# The Master Prompt

Open Claude Code in this folder. Type `/model` & pick Claude Opus 5.6 at medium effort. Then send:

```
You are my quant engineer. Build everything in this article, one part
at a time: CLAUDE.md → deny rules → data with the 2026-11-01 exam line
→ Scout → backtest → trial log → Skeptic → trade autopsy → Coach +
promotion gate + next_focus.py → Rust engine → risk gate → live loop →
schedule. I am not a coder, so explain each step in plain words. Before
you start, tell me in two sentences what you plan to do. After each
part, show me how to check it & wait for my go. Real data only. Never
invent a number. Never predict prices. Never place a real order. Never
edit risk/ after I approve it. Paper only until I sign rung 4.
```

This repo already contains a working reference build of every part, so you can also ask:

```
Read CLAUDE.md, README.md and opus/master-prompt.md. Check each part of the desk
against the article: run ./scripts/check_repo.sh and explain every PASS / REJECT
line in plain words. Change nothing yet. Tell me your plan in 2 sentences first.
```

It builds. You check. You sign.
