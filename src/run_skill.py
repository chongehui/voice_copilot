"""Apply a SKILL.md to an input file using Claude, and save the result.

Usage:
    python src/run_skill.py <skill file> <input file> <output file>
"""
import sys
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()                  # loads ANTHROPIC_API_KEY from .env into the environment
client = anthropic.Anthropic() # the client finds the key automatically

MODEL = "claude-sonnet-5-5"    # good balance of quality and cost; change in one place


def run_skill(skill_path, input_path, output_path):
    skill = Path(skill_path).read_text()      # the instructions
    user_input = Path(input_path).read_text() # the material to work on

    print(f"Asking Claude ({MODEL})... this can take a few minutes.")
    start = time.perf_counter()
    # Stream the reply: it arrives in pieces, so long replies don't time out.
    with client.messages.stream(
        model=MODEL,
        max_tokens=64000,                     # upper limit on the reply, including Claude's thinking
        system=skill,                         # the skill becomes Claude's instructions
        messages=[{"role": "user", "content": user_input}],
    ) as stream:
        response = stream.get_final_message() # wait for the end and join the pieces into one reply
    seconds = time.perf_counter() - start

    # Stop with a clear message instead of saving a broken file.
    if response.stop_reason == "max_tokens":
        sys.exit("Stopped: the reply was cut off at max_tokens. Raise max_tokens and run again.")
    if response.stop_reason == "refusal":
        sys.exit("Stopped: Claude declined this request.")

    # The reply is a list of blocks. Claude thinks first, so the first block is
    # usually a hidden "thinking" block. Keep only the text blocks.
    result = ""
    for block in response.content:
        if block.type == "text":
            result += block.text

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)  # create the folder if needed
    out.write_text(result)

    print(f"Saved {out} in {seconds:.1f}s "
          f"({response.usage.input_tokens} tokens in, {response.usage.output_tokens} out)")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)                        # show the usage text if arguments are wrong
        sys.exit(1)
    run_skill(sys.argv[1], sys.argv[2], sys.argv[3])
