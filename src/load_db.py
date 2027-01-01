"""Load the scores from every run into a small SQLite database, ready for SQL questions.

Usage:
    python src/load_db.py      rebuild results/calls.db from all the scores.json files

No AI calls, so it is free to run. Run it again whenever there are new scores.
"""
import json
import sqlite3
from pathlib import Path

RESULTS = Path("results")
DB_FILE = RESULTS / "calls.db"

# Two tables: one row per call, and one row per check within a call.
# call_id links them, so every check can be traced back to its call.
# "passed" is stored as 1 or 0, so the average of the column is the pass rate.
TABLES = """
CREATE TABLE calls (
    call_id   INTEGER PRIMARY KEY,
    run       TEXT,       -- the run folder, e.g. 2026-12-22_005102
    prompt    TEXT,       -- 'before' or 'after' the approved prompt fix
    test_id   TEXT,       -- e.g. T10
    name      TEXT,
    passed    INTEGER,    -- 1 = every check passed, 0 = at least one failed
    turns     INTEGER,    -- number of bot replies
    ended_by  TEXT        -- end_call, transfer or max_turns
);
CREATE TABLE checks (
    call_id    INTEGER,   -- which call this check belongs to
    check_text TEXT,
    passed     INTEGER,   -- 1 or 0
    category   TEXT,      -- the failure category, or 'None' if it passed
    reason     TEXT       -- the judge's one-sentence reason
);
"""


def main():
    # Start from an empty database each time, so no call is ever loaded twice.
    # Nothing is lost: everything in it comes from the scores.json files.
    DB_FILE.unlink(missing_ok=True)
    db = sqlite3.connect(DB_FILE)
    db.executescript(TABLES)

    # Run folders are named by date and time, so sorting them puts the oldest first.
    prompt = "before"
    call_id = 0
    for run_folder in sorted(p for p in RESULTS.iterdir() if p.is_dir()):
        scores_file = run_folder / "scores.json"
        if not scores_file.exists():
            print(f"{run_folder.name}  skipped: not scored yet")
            continue

        scores = json.loads(scores_file.read_text())
        for s in scores:
            call_id += 1
            # Each ? is filled with the matching value from the list that follows.
            db.execute(
                "INSERT INTO calls VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                [call_id, run_folder.name, prompt, s["id"], s["name"], s["passed"], s["turns"], s["ended_by"]],
            )
            for c in s["checks"]:
                db.execute(
                    "INSERT INTO checks VALUES (?, ?, ?, ?, ?)",
                    [call_id, c["check"], c["passed"], c["category"], c["reason"]],
                )
        print(f"{run_folder.name}  {len(scores):2} calls  {prompt} the fix")

        # If a fix was approved from this run, every later run used the new prompt.
        heal_file = run_folder / "heal.json"
        if heal_file.exists() and json.loads(heal_file.read_text())["approved"]:
            prompt = "after"

    db.commit()      # save the changes to the file
    db.close()
    print(f"\nLoaded {call_id} calls into {DB_FILE}")


if __name__ == "__main__":
    main()
