# voice_copilot – deliverables tracker

Tick a box by changing `[ ]` to `[x]`. Commit after each step.

## Step 0 – Setup
- [x] VS Code, Git and GitHub account checked
- [x] Python 3.13 installed
- [x] `code` command and Git identity set
- [x] Repo created on GitHub and cloned
- [x] Folder structure agreed
- [x] Virtual environment created (`.venv`)
- [x] `requirements.txt` added and installed
- [x] `.env` gitignored and `.env.example` added
- [x] First commit pushed

## Step 1 – Discovery transcript
- [x] `data/discovery_call.md` (Malaysian telco, recontracting/upsell)

## Step 2 – Skill 1: transcript → bot spec
- [x] `skills/transcript-to-spec/SKILL.md`
- [x] `src/run_skill.py`
- [x] `outputs/bot_spec.md` generated

## Step 3 – Skill 2: spec → system prompt + tests
- [x] `skills/spec-to-prompt/SKILL.md`
- [x] `outputs/system_prompt.md`
- [x] `skills/spec-to-tests/SKILL.md`
- [x] `outputs/test_cases.json` (10 scenarios)

## Step 4 – Simulator
- [ ] `src/simulate.py`
- [ ] Transcripts saved for all 10 scenarios

## Step 5 – Evaluator
- [ ] `src/evaluate.py` (LLM-as-judge)
- [ ] Baseline scores saved

## Step 6 – Self-healing loop
- [ ] `src/heal.py` proposes a prompt fix
- [ ] Fix approved by me and tests re-run
- [ ] Before/after scores compared

## Step 7 – SQL
- [ ] `src/load_db.py` loads results into SQLite
- [ ] `sql/queries.sql`: pass rate by scenario; most common failure reason; average turns per call

## Step 8 – Measure (skipped: focus is the self-healing loop)
- [ ] Timed writing spec + prompt by hand
- [ ] Timed the pipeline run
- [ ] `docs/timing.md` with the build-time cut

## Step 9 – Demo pack
- [ ] README (what it does, how to run it, before/after results)
- [ ] `docs/demo_script.md` (5 minutes)
- [ ] Demo rehearsed end to end
