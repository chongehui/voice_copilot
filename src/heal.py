"""Propose a fix to the bot's prompt from the failed tests, and apply it only if you approve.

Usage:
    python src/heal.py      read the newest scored run, propose one edit and ask y/n

Run it in your own terminal: it waits for you to type y or n.
"""
import json
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()                         # loads ANTHROPIC_API_KEY from .env into the environment
client = anthropic.Anthropic()        # the client finds the key automatically

MODEL = "claude-sonnet-5-5"           # the healer
PRICE_IN = 2.00                       # Sonnet 5.5, US dollars per million input tokens
PRICE_OUT = 10.00                     # Sonnet 5.5, US dollars per million output tokens
PROMPT_FILE = Path("outputs/system_prompt.md")   # the bot's prompt: the file the healer edits

# The healer's instructions.
HEAL_PROMPT = """You fix the system prompt of a voice bot in a contact centre after some of its test calls failed.
You will get the bot's spec, its current system prompt and the failed calls. Each failed call comes with the checks it failed and a QA reviewer's reason.

Work out what in the prompt caused the failure, then propose one small edit to fix it.

Rules:
- Diagnosis: explain which wording in the prompt led the bot to behave this way, quoting it.
- Make one small edit that replaces one passage of the prompt. Prefer adding a sentence to the section where the rule belongs. Do not rewrite whole sections.
- Follow the spec. Never add offers, prices, facts or promises that are not in the spec.
- Where the spec leaves something open, play safe: the bot promises nothing and offers a transfer to a colleague or a callback.
- Write a general rule for this kind of situation, not a patch for one call. Do not mention customer names, test ids, tests or the reviewer.
- Match the prompt's style: short, plain sentences, like the text around your edit.
- Do not change the "Customer record" section at the end of the prompt.
- old_text: copy it exactly from the current prompt, character for character. Make it long enough to appear only once.
- new_text: the full text that replaces old_text. To add a sentence, repeat old_text and add your sentence to it.
- why_safe: one or two sentences on how the edit follows the spec and why it should not change how the bot handles other calls."""

# The form the healer must fill in. The API guarantees the reply matches it.
ANSWER_FORM = {
    "type": "object",
    "properties": {
        "diagnosis": {"type": "string"},   # first, so the healer explains before it proposes
        "old_text": {"type": "string"},
        "new_text": {"type": "string"},
        "why_safe": {"type": "string"},
    },
    "required": ["diagnosis", "old_text", "new_text", "why_safe"],
    "additionalProperties": False,
}


def describe_failures(run_folder, scores):
    """Write out every failed call: the checks it failed, the judge's reasons and the transcript."""
    # evaluate.py scored the call files in this same order, so the first score belongs to the first file.
    calls = [json.loads(p.read_text()) for p in sorted(run_folder.glob("T*.json"))]
    if [c["id"] for c in calls] != [s["id"] for s in scores]:
        sys.exit(f"Stopped: the calls in {run_folder} don't match its scores.json.")

    text = ""
    for call, score in zip(calls, scores):
        if score["passed"]:
            continue                  # the healer only sees failed calls
        text += "## Failed call\n\nFailed checks:\n"
        for c in score["checks"]:
            if not c["passed"]:
                text += f"- {c['check']}\n  Reason: {c['reason']}\n"
        # Write the transcript as plain lines, e.g. "Bot: Hello, this is Aina..."
        transcript = "\n".join(f"{line['speaker'].title()}: {line['text']}" for line in call["transcript"])
        text += f"\nTranscript:\n{transcript}\n\n"
    return text


def main():
    # Use the newest run that has been scored. Run folders are named by date and time,
    # so after sorting, the newest is last.
    scored_runs = sorted(p.parent for p in Path("results").glob("*/scores.json"))
    if not scored_runs:
        sys.exit("No scored runs yet. Run simulate.py and evaluate.py first.")
    run_folder = scored_runs[-1]
    scores = json.loads((run_folder / "scores.json").read_text())

    failed = [s for s in scores if not s["passed"]]
    if not failed:
        print(f"All tests passed in {run_folder}. Nothing to heal.")
        return

    spec = Path("outputs/bot_spec.md").read_text()
    prompt = PROMPT_FILE.read_text()
    message = (
        f"# Bot spec\n\n{spec}\n\n"
        f"# Current system prompt\n\n{prompt}\n\n"
        f"# Failed calls\n\n{describe_failures(run_folder, scores)}"
    )

    print(f"Asking the healer about {len(failed)} failed call(s) from {run_folder}...")
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,             # upper limit on the reply, including Claude's thinking
        system=HEAL_PROMPT,
        messages=[{"role": "user", "content": message}],
        output_config={"format": {"type": "json_schema", "schema": ANSWER_FORM}},
    )
    # Stop unless the healer finished normally (not cut off, refused or off the form).
    if response.stop_reason != "end_turn":
        sys.exit(f"Stopped: the healer did not finish ({response.stop_reason}).")

    # The reply is the filled-in form, as JSON text. Turn it into Python data.
    reply = next(block.text for block in response.content if block.type == "text")
    fix = json.loads(reply)

    # Show the proposal.
    print(f"\nDIAGNOSIS\n{fix['diagnosis']}")
    print(f"\nOLD TEXT\n{fix['old_text']}")
    print(f"\nNEW TEXT\n{fix['new_text']}")
    print(f"\nWHY IT'S SAFE\n{fix['why_safe']}")
    cost = (response.usage.input_tokens * PRICE_IN + response.usage.output_tokens * PRICE_OUT) / 1_000_000
    print(f"\nHealer used {response.usage.input_tokens:,} input and "
          f"{response.usage.output_tokens:,} output tokens, about ${cost:.2f}")

    # The old text must appear exactly once, or we can't tell where the fix goes.
    times_found = prompt.count(fix["old_text"])
    if times_found != 1:
        sys.exit(f"Stopped: the old text appears {times_found} times in the prompt, not once. Nothing changed.")

    # A person decides. Nothing changes unless you type y.
    approved = input("\nApply this fix? (y/n) ").strip().lower() == "y"
    if approved:
        PROMPT_FILE.write_text(prompt.replace(fix["old_text"], fix["new_text"]))
        print(f"Fix applied to {PROMPT_FILE}.")
    else:
        print("Fix not applied. The prompt is unchanged.")

    # Keep the proposal and your decision next to the failures it was meant to fix.
    fix["approved"] = approved
    out = run_folder / "heal.json"
    out.write_text(json.dumps(fix, indent=2, ensure_ascii=False))  # keep Mandarin readable
    print(f"Saved to {out}")


if __name__ == "__main__":
    main()
