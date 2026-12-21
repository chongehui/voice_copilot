# voice_copilot – guidance for Claude

## What this project is
A small working "bot-building copilot" for voice-AI contact-centre agents (text only, no voice). It takes a customer discovery call transcript and produces a tested, self-improving bot:

1. **Discovery transcript** – `data/discovery_call.md` (fictional Malaysian telco Kenari Mobile; outbound recontracting/upsell calls)
2. **Skill 1: transcript → bot spec** – `skills/transcript-to-spec/SKILL.md`
3. **Skills 2 and 3: spec → system prompt + 10 test scenarios** – `skills/spec-to-prompt/SKILL.md` writes the prompt and `skills/spec-to-tests/SKILL.md` writes the tests. They are separate so the tests are written from the spec alone, without seeing the prompt.
4. **Simulator** – an LLM plays the customer for each scenario and talks to the bot; transcripts saved (`src/simulate.py`)
5. **Evaluator** – LLM-as-judge scores each transcript against the spec (`src/evaluate.py`)
6. **Self-healing loop** – analyse failed tests, propose a prompt fix, re-run, compare before/after; a human approves the change (`src/heal.py`)
7. **SQL** – load results into SQLite and answer three questions: pass rate by scenario; most common failure reason; average turns per call (`src/load_db.py`, `sql/queries.sql`)
8. **Measure** – build time by hand vs with the pipeline (`docs/timing.md`)
9. **Demo pack** – README (what it does, how to run it, before/after results) and a 5-minute demo script (`docs/demo_script.md`)

Progress is tracked in `tracker.md`.

## Folder structure
```
voice_copilot/
├── CLAUDE.md
├── README.md               # Step 9
├── tracker.md              # deliverables checklist
├── requirements.txt
├── .env.example            # placeholder key (committed)
├── .env                    # real key (never committed)
├── data/discovery_call.md
├── skills/
│   ├── transcript-to-spec/SKILL.md
│   ├── spec-to-prompt/SKILL.md
│   └── spec-to-tests/SKILL.md
├── outputs/                # bot_spec.md, system_prompt.md, test_cases.json
├── src/                    # run_skill.py, simulate.py, evaluate.py, heal.py, load_db.py
├── sql/queries.sql
├── results/                # transcripts, scores and calls.db, one folder per run
└── docs/                   # timing.md, demo_script.md
```

## Tech
- macOS (Apple chip), VS Code, Python 3.13 in `.venv`, Anthropic Python SDK, `python-dotenv`, SQLite (built into Python).
- Model: `claude-sonnet-5-5`, set once as `MODEL` near the top of each script.
- Plain `python3` on this Mac is Apple's 3.9. Always work inside the venv: `source .venv/bin/activate`, then use `python`.

## How to work with Ehui (important)
- Ehui is a product person, not an engineer, and must be able to explain every line. Keep code short, simple and well commented. No frameworks, classes or clever tricks unless they are really needed.
- Ehui drives and Claude explains. Go one step at a time. Before changing files, say what you will change and why, then make small changes Ehui can review.
- Check Ehui understands before moving to the next step.
- Ehui is new to the terminal and Git. Explain each command in one sentence. Let Ehui run `git add`, `git commit` and `git push` themselves.
- After each pipeline step: tick it in `tracker.md`, commit with a clear message (e.g. "Add evaluator") and push, so the history tells the build story.
- After each step, give one short talking point Ehui can use to explain what it does and why it matters, and add it under that step in `tracker.md`.
- Writing style: no Oxford comma. Write "A, B and C", never "A, B, and C".

## Secrets
- The API key lives only in `.env`, which is gitignored. `.env.example` holds a placeholder and is committed.
- Never open, print or commit `.env`, and never put a key in code or in chat.
- Before every commit, `git status` must not list `.env` or `.venv`. GitHub push protection is on and rejects pushes that contain keys.

## Private notes
`notes/` is gitignored. At the start of a session, read `notes/handoff.md` if it exists: it holds current status, open decisions and drafts for the next step.
