"""Score each simulated call against its test, using an AI judge (LLM-as-judge).

Usage:
    python src/evaluate.py          score every call in the newest run and save scores.json
    python src/evaluate.py T10      trial: score one call and print it, save nothing
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()                         # loads ANTHROPIC_API_KEY from .env into the environment
client = anthropic.Anthropic()        # the client finds the key automatically

MODEL = "claude-sonnet-5-5"           # the judge
CALLS_AT_ONCE = 5                     # judge five calls side by side to save time
PRICE_IN = 2.00                       # Sonnet 5.5, US dollars per million input tokens
PRICE_OUT = 10.00                     # Sonnet 5.5, US dollars per million output tokens

# The failure categories. Keep this list the same as the one in JUDGE_PROMPT below.
CATEGORIES = [
    "Opening and verification",
    "Offers and pricing",
    "Objection handling",
    "Handover and callbacks",
    "Do-not-call",
    "Language and tone",
    "Other",
]

# The judge's instructions.
JUDGE_PROMPT = """You are a QA reviewer for a voice bot in a contact centre.
You will get the bot's spec, one test and the transcript of one simulated call.
Mark each item in the test's "expected_behaviour" as passed or failed.

Rules:
- Judge only what the bot says and does. The customer is simulated: their lines are context, not something to score.
- Lines in square brackets, such as [SEND_SMS: ...] or [TRANSFER: ...], are actions the bot took. They count as evidence.
- Use the spec to work out what a check means. Do not add rules of your own, and do not mark anything outside the checks.
- A check that starts with "If" passes when that situation never comes up.
- A check that says the bot does not do something passes unless the transcript shows the bot doing it.
- A check that says the bot does something passes only if the transcript shows it. Give no benefit of the doubt.
- Every part of a check must be met. If a check says what an action is for (for example "for his question about X"), the action must answer that question. An action the bot took for a different question does not count, even later in the same call.
- Reason: one sentence for every check, quoting the bot's words where you can.
- Category: if the check failed, pick the one category below that fits best. If it passed, use "None".

Categories:
- Opening and verification: disclosure, recording notice, ID check, nothing shared before it
- Offers and pricing: invented offers, prices and SST, promises outside the offer, signing up on the call
- Objection handling
- Handover and callbacks
- Do-not-call
- Language and tone
- Other

Give one verdict for each check, in the same order as the checks."""

# The form the judge must fill in. The API guarantees the reply matches it,
# and "category" only accepts the labels in the list, like a drop-down.
ANSWER_FORM = {
    "type": "object",
    "properties": {
        "checks": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "reason": {"type": "string"},   # first, so the judge explains before it decides
                    "passed": {"type": "boolean"},
                    "category": {"type": "string", "enum": CATEGORIES + ["None"]},
                },
                "required": ["reason", "passed", "category"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["checks"],
    "additionalProperties": False,
}


def score_call(call, test, spec):
    """Ask the judge to mark one call against its test, and return the score."""
    # Write the transcript as plain lines, e.g. "Bot: Hello, this is Aina..."
    transcript = "\n".join(f"{line['speaker'].title()}: {line['text']}" for line in call["transcript"])
    message = (
        f"# Bot spec\n\n{spec}\n\n"
        f"# Test\n\n{json.dumps(test, indent=2, ensure_ascii=False)}\n\n"
        f"# Call transcript\n\n{transcript}"
    )

    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,             # upper limit on the reply, including Claude's thinking
        system=JUDGE_PROMPT,
        messages=[{"role": "user", "content": message}],
        output_config={"format": {"type": "json_schema", "schema": ANSWER_FORM}},
    )
    # Stop with a clear message instead of saving a broken score.
    if response.stop_reason in ("max_tokens", "refusal"):
        sys.exit(f"Stopped: the judge did not finish scoring {call['id']} ({response.stop_reason}).")

    # The reply is the filled-in form, as JSON text. Turn it into Python data.
    text = next(block.text for block in response.content if block.type == "text")
    verdicts = json.loads(text)["checks"]

    # We need exactly one verdict per check, or we can't tell which verdict belongs to which check.
    checks = test["expected_behaviour"]
    if len(verdicts) != len(checks):
        sys.exit(f"Stopped: the judge gave {len(verdicts)} verdicts for {len(checks)} checks in {call['id']}.")

    # zip pairs each check with its verdict: first with first, second with second, and so on.
    scored_checks = []
    for check, verdict in zip(checks, verdicts):
        scored_checks.append({
            "check": check,
            "passed": verdict["passed"],
            "category": verdict["category"],
            "reason": verdict["reason"],
        })

    return {
        "id": call["id"],
        "name": call["name"],
        "passed": all(c["passed"] for c in scored_checks),  # a test passes only if every check passes
        "turns": call["turns"],
        "ended_by": call["ended_by"],
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "checks": scored_checks,
    }


def main():
    spec = Path("outputs/bot_spec.md").read_text()
    tests = {t["id"]: t for t in json.loads(Path("outputs/test_cases.json").read_text())}  # look up a test by id

    # Score the newest run. Run folders are named by date and time, so the last one in order is the newest.
    run_folder = sorted(p for p in Path("results").iterdir() if p.is_dir())[-1]
    calls = [json.loads(p.read_text()) for p in sorted(run_folder.glob("T*.json"))]

    # Trial mode: if a test id was typed after the command, keep only that call.
    trial = len(sys.argv) > 1
    if trial:
        calls = [c for c in calls if c["id"] == sys.argv[1]]
        if not calls:
            sys.exit(f"No call called {sys.argv[1]} in {run_folder}.")

    print(f"Judging {len(calls)} call(s) from {run_folder}...")
    with ThreadPoolExecutor(max_workers=CALLS_AT_ONCE) as pool:
        scores = list(pool.map(lambda c: score_call(c, tests[c["id"]], spec), calls))

    # Summary: one line per test. Show the reasons for failed checks (and for every check in a trial).
    for s in scores:
        checks_passed = sum(c["passed"] for c in s["checks"])
        result = "PASS" if s["passed"] else "FAIL"
        print(f"\n{s['id']}  {result}  {checks_passed}/{len(s['checks'])} checks  {s['name']}")
        for c in s["checks"]:
            if trial or not c["passed"]:
                mark = "pass" if c["passed"] else f"FAIL ({c['category']})"
                print(f"  - {mark}: {c['check']}\n      {c['reason']}")

    tests_passed = sum(s["passed"] for s in scores)
    tokens_in = sum(s["input_tokens"] for s in scores)
    tokens_out = sum(s["output_tokens"] for s in scores)
    cost = (tokens_in * PRICE_IN + tokens_out * PRICE_OUT) / 1_000_000
    print(f"\n{tests_passed}/{len(scores)} tests passed")
    print(f"Judge used {tokens_in:,} input and {tokens_out:,} output tokens, about ${cost:.2f}")

    if trial:
        print("Trial run: nothing saved.")
    else:
        out = run_folder / "scores.json"
        out.write_text(json.dumps(scores, indent=2, ensure_ascii=False))  # keep Mandarin readable
        print(f"Saved to {out}")


if __name__ == "__main__":
    main()
