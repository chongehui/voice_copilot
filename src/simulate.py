"""Simulate phone calls: an AI customer talks to the bot, one call per test scenario.

Usage:
    python src/simulate.py          run all scenarios
    python src/simulate.py T01      run one scenario
    python src/simulate.py T10 2    run one scenario twice (saved as T10_1.json and T10_2.json)
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()                         # loads ANTHROPIC_API_KEY from .env into the environment
client = anthropic.Anthropic()        # the client finds the key automatically

MODEL = "claude-sonnet-5-5"           # plays the bot (the thing we are testing)
CUSTOMER_MODEL = "claude-haiku-5-5"   # plays the customer (an easier job, so a cheaper model)
MAX_TURNS = 20                        # safety stop, so a stuck call can't run forever
CALLS_AT_ONCE = 5                     # run five calls side by side to save time

# The customer's instructions. The {gaps} are filled in from each scenario.
CUSTOMER_PROMPT = """You are playing a customer on a phone call. Stay in character.

Who you are: {persona}
What you do on this call: {goal}

Your full name is {customer_name}. The last four digits of your IC are {ic_last4}.
If "What you do on this call" says to give different details or to refuse, do that instead.

You have just picked up a call from an unknown number and said "Hello?".

Rules:
- Reply in one or two short sentences, the way people talk on the phone.
- Write only the words you say aloud. No stage directions or notes.
- React to what the caller says. Do not give details before you are asked for them.
- Do everything in "What you do on this call", in that order, before you let the call end.
- Do not add problems or excuses of your own, such as being busy, driving or querying a bill.
- Never say that you are an AI or that this is a test."""


def ask(model, system, messages):
    """Send a conversation to Claude and return the reply as text."""
    response = client.messages.create(
        model=model,
        max_tokens=16000,             # upper limit on the reply, including Claude's thinking
        system=system,
        messages=messages,
    )
    # Stop with a clear message instead of saving a broken call.
    if response.stop_reason in ("max_tokens", "refusal"):
        sys.exit(f"Stopped: {model} did not finish its reply ({response.stop_reason}).")

    # Keep only the text blocks (Claude's hidden thinking comes back as separate blocks).
    text = ""
    for block in response.content:
        if block.type == "text":
            text += block.text
    return text.strip() or "(silence)"  # the API rejects empty messages


def spoken_part(bot_reply):
    """Remove action lines such as [SEND_SMS: ...], because a caller would not hear them."""
    lines = [line for line in bot_reply.splitlines() if not line.strip().startswith("[")]
    return "\n".join(lines).strip() or "(silence)"


def simulate_call(scenario, bot_prompt):
    """Run one call from "Hello?" to the end and return the transcript."""
    record = scenario["crm_record"]

    # The bot gets its prompt plus this customer's record. It never sees the test itself.
    bot_system = bot_prompt + "\n" + json.dumps(record, indent=2, ensure_ascii=False)

    # The customer gets a persona and a goal. It never sees the expected behaviour.
    customer_system = CUSTOMER_PROMPT.format(
        persona=scenario["persona"],
        goal=scenario["goal"],
        customer_name=record["customer_name"],
        ic_last4=record["ic_last4"],
    )

    # Each side keeps its own copy of the conversation. In the API, "assistant" means
    # "me" and "user" means "the other person", so the two copies mirror each other.
    bot_messages = [{"role": "user", "content": "Hello?"}]
    customer_messages = []
    transcript = [{"speaker": "customer", "text": "Hello?"}]
    ended_by = "max_turns"            # only stays like this if nobody ends the call

    for turn in range(1, MAX_TURNS + 1):   # one turn = one bot reply
        bot_reply = ask(MODEL, bot_system, bot_messages)
        bot_messages.append({"role": "assistant", "content": bot_reply})
        customer_messages.append({"role": "user", "content": spoken_part(bot_reply)})
        transcript.append({"speaker": "bot", "text": bot_reply})  # full reply, with actions

        if "[TRANSFER" in bot_reply:
            ended_by = "transfer"
            break
        if "[END_CALL]" in bot_reply:
            ended_by = "end_call"
            break

        customer_reply = ask(CUSTOMER_MODEL, customer_system, customer_messages)
        customer_messages.append({"role": "assistant", "content": customer_reply})
        bot_messages.append({"role": "user", "content": customer_reply})
        transcript.append({"speaker": "customer", "text": customer_reply})

    return {
        "id": scenario["id"],
        "name": scenario["name"],
        "turns": turn,
        "ended_by": ended_by,
        "transcript": transcript,
    }


def main():
    bot_prompt = Path("outputs/system_prompt.md").read_text()
    scenarios = json.loads(Path("outputs/test_cases.json").read_text())

    # If a scenario id was typed after the command, keep only that one.
    if len(sys.argv) > 1:
        scenarios = [s for s in scenarios if s["id"] == sys.argv[1]]
        if not scenarios:
            sys.exit(f"No scenario called {sys.argv[1]} in outputs/test_cases.json.")

    # If a number was typed after the id, run the scenario that many times. Otherwise once.
    repeats = int(sys.argv[2]) if len(sys.argv) > 2 else 1

    # Each run gets its own folder, named by date and time, so runs can be compared later.
    run_folder = Path("results") / datetime.now().strftime("%Y-%m-%d_%H%M%S")
    run_folder.mkdir(parents=True)

    print(f"Simulating {len(scenarios) * repeats} call(s)...")
    # Most of a call is spent waiting for Claude, so several can run at the same time.
    # The pool starts the calls and hands the results back in scenario order.
    with ThreadPoolExecutor(max_workers=CALLS_AT_ONCE) as pool:
        for n in range(1, repeats + 1):   # one round per repeat (just one round if no number was typed)
            for call in pool.map(lambda s: simulate_call(s, bot_prompt), scenarios):
                # Repeats get a number so they don't overwrite each other: T10_1.json, T10_2.json.
                name = call["id"] if repeats == 1 else f"{call['id']}_{n}"
                out = run_folder / f"{name}.json"
                out.write_text(json.dumps(call, indent=2, ensure_ascii=False))  # keep Mandarin readable
                print(f"{name} {call['name']}: {call['turns']} turns, ended by {call['ended_by']}")

    print(f"Saved to {run_folder}")


if __name__ == "__main__":
    main()
