# voice_copilot – deliverables tracker

Tick a box by changing `[ ]` to `[x]`. Commit after each step. Each finished step ends with a talking point.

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

> **Talking point:** "Secrets never reached GitHub. `.env` was gitignored before the first commit and `.env.example` documents what to configure. I pinned Python per project with a virtual environment – the hygiene you'd expect when building bots on bank and telco customer data."

## Step 1 – Discovery transcript
- [x] `data/discovery_call.md` (Malaysian telco, recontracting/upsell)

> **Talking point:** "I started where every bot build starts: a discovery call. I deliberately planted the hard cases – scam fears, Manglish, vulnerable customers and handover triggers – because a spec is only as good as discovery and those are what break bots in production."

## Step 2 – Skill 1: transcript → bot spec
- [x] `skills/transcript-to-spec/SKILL.md`
- [x] `src/run_skill.py`
- [x] `outputs/bot_spec.md` generated

> **Talking point:** "The first skill turns a 45-minute discovery call into a spec the client can sign off, in about two minutes. Every rule names who said it, and the skill is told never to invent offers, so anything unclear becomes an open question instead of a guess. That matters because an invented offer on a live telco call is a compliance incident, not a typo."

## Step 3 – Skill 2: spec → system prompt + tests
- [x] `skills/spec-to-prompt/SKILL.md`
- [x] `outputs/system_prompt.md`
- [x] `skills/spec-to-tests/SKILL.md`
- [x] `outputs/test_cases.json` (10 scenarios)

> **Talking points:**
> - "The spec goes through two separate skills. One writes the bot's prompt and the other writes the tests, and the test writer never sees the prompt. It's the same reason QA writes tests from requirements rather than from the developer's code."
> - "When I reviewed the first prompt, I found my skill had leaked its own instructions into it. I fixed the skill rather than hand-editing the prompt, so the pipeline stays repeatable."
> - "The copilot drafted 10 test scenarios in two minutes. I signed them off as a QA lead would: I tightened one test using what the client actually said on the call, and removed one rule the test had made up. The copilot does the drafting, and a person stays responsible for the acceptance criteria."

## Step 4 – Simulator
- [x] `src/simulate.py`
- [x] Transcripts saved for all 10 scenarios

> **Talking points:**
> - "The simulator puts two AIs on a call. One plays the bot and a cheaper model plays the customer, with a persona and a goal from the test. Neither sees the expected behaviour, so the bot can't copy the answers and the customer can't steer it towards a pass."
> - "Before scoring anything, I read the first run and found three calls where the simulated customer went off script, so the test was at fault, not the bot. I fixed the simulator and clarified one test's goal, because scoring the bot on broken tests would send the self-healing loop after problems that don't exist."

## Step 5 – Evaluator
- [x] `src/evaluate.py` (LLM-as-judge)
- [x] Baseline scores saved

> **Talking points:**
> - "An AI judge marks every call against the signed-off tests, one check at a time. It reads the spec but never the bot's prompt. Each failure gets a reason and a category from a fixed list, so results can be counted, not just read."
> - "Before trusting the judge, I tested it on a call I knew should fail, and it passed it. Making it think harder didn't help; one clearer rule did. After the fix it caught the failure in 6 of 7 runs, up from none, and I've noted that wobble for the before/after comparison."
> - "The baseline is 9 of 10. The one failure is the bot telling a heavy user there's nothing better than his plan, when the spec leaves that open. That's the case the self-healing loop goes after next."

## Step 6 – Self-healing loop
- [x] `src/heal.py` proposes a prompt fix
- [x] Fix approved by me and tests re-run
- [x] Before/after scores compared

> **Talking points:**
> - "The healer reads the failed calls and the judge's reasons, finds the cause in the prompt and proposes one small edit. Nothing changes until a person approves it. It found the real cause by itself: the bot never felt unsure, because its offer list made the top plan look like a complete answer."
> - "Its first fix was right about the cause but too broad. It would have offered a human to every top-plan customer and clashed with the competitor rule. I narrowed it in review before approving, the way a lead edits a pull request."
> - "Before the fix, the bot never offered a handover in three calls and the judge failed two of them. After it, the bot offered one itself in all three calls and the other nine tests still pass. The samples are small and both the calls and the judge vary, so I say it passed on re-runs, not that it's proven."

## Step 7 – SQL
- [x] `src/load_db.py` loads results into SQLite
- [x] `sql/queries.sql`: pass rate by scenario; most common failure reason; average turns per call

> **Talking points:**
> - "I loaded every scored call into a small database, so I can ask questions in SQL instead of rereading transcripts. It shows the failing scenario going from one pass in three to three in three, while the other nine held."
> - "I always show the number of calls next to the pass rate. Nine scenarios say 100%, but each was run only once on each version of the prompt. The tenth shows why that matters: before the fix, the bot made the same mistake in all three calls and the judge still passed one of them. If I'd run it once and landed on that pass, the table would have said 100% and hidden the problem. So 100% of one call is a good sign, not proof. Before going live I'd run every scenario many more times and agree the pass mark with the client."

## Step 8 – Measure (skipped: focus is the self-healing loop)
- [ ] Timed writing spec + prompt by hand
- [ ] Timed the pipeline run
- [ ] `docs/timing.md` with the build-time cut

## Step 9 – Demo pack
- [ ] README (what it does, how to run it, before/after results)
- [ ] `docs/demo_script.md` (5 minutes)
- [ ] Demo rehearsed end to end
