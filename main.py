"""Smallest Sweetheart: a warm companion answering one conversation turn.

Reads one JSON case (name, mood, history, message) and writes one JSON line
{"reply": ..., "remember": [...]}. Pure standard library, deterministic.
The case comes from $MAKEFUN_INPUT_DIR/<id>.in (default /input, one file per
run) and the answer goes to $MAKEFUN_OUTPUT_DIR/<id>.out (default /output);
with no input directory it reads stdin and writes stdout.
"""
import glob
import json
import os
import re
import sys

MOODS = {
    "happy": "yay wonderful delighted celebrate glad sunshine",
    "sad": "sorry hug comfort gentle tissues heart",
    "tired": "rest nap cozy recharge cheer pillow",
    "anxious": "breathe steady safe calm slowly grounded",
    "angry": "vent unfair fuming rant frustrating steam",
    "excited": "thrilling buzzing woohoo eager ecstatic hype",
    "lonely": "company together friend beside alone visit",
    "bored": "game puzzle adventure explore riddle quest",
}

WORD = re.compile(r"[^\W_]+", re.UNICODE)


def words(text):
    return WORD.findall(text)


def names(text):
    return [w for w in words(text) if w[0].isupper() and w != "I"]


def answer(case):
    name = case["name"]
    mood_word = MOODS[case["mood"]].split()[0]
    message = case["message"]
    mwords = {w.lower() for w in words(message) if len(w) >= 3}
    recalled = []
    for line in case["history"]:
        if line.startswith("user: "):
            text = line[6:]
            if mwords & {w.lower() for w in words(text) if len(w) >= 3}:
                for n in names(text):
                    if n not in recalled:
                        recalled.append(n)
    if recalled:
        reply = "oh %s, %s! i remember %s, and i am here with you." % (
            name, mood_word, " and ".join(recalled))
    else:
        reply = "oh %s, %s! i am here with you, listening." % (name, mood_word)
    remember = ["mentioned " + n for n in dict.fromkeys(names(message))]
    return {"reply": reply, "remember": remember}


# The grader mounts the case at $MAKEFUN_INPUT_DIR/<id>.in (default /input)
# and reads the answer from $MAKEFUN_OUTPUT_DIR/<id>.out (default /output);
# on a developer machine the driver sets both variables.
INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def resolve(arg):
    """Turn one command-line argument into case files: a file, a bare case
    id (looked up under the input dir), or a directory of .in files."""
    if os.path.isfile(arg):
        return [arg]
    if os.path.isdir(arg):
        return sorted(glob.glob(os.path.join(arg, "*.in")))
    for cand in (INPUT_DIR + "/" + arg + ".in", INPUT_DIR + "/" + arg):
        if os.path.isfile(cand):
            return [cand]
    return []


def main():
    paths = [p for a in sys.argv[1:] for p in resolve(a)]
    if not paths and os.path.isdir(INPUT_DIR):
        paths = sorted(glob.glob(INPUT_DIR + "/*.in"))
    if paths:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        for path in paths:
            with open(path, encoding="utf-8") as f:
                case = json.load(f)
            stem = os.path.basename(path)
            stem = stem[:-3] if stem.endswith(".in") else stem
            with open(OUTPUT_DIR + "/" + stem + ".out", "w",
                      encoding="utf-8") as f:
                f.write(json.dumps(answer(case), ensure_ascii=False) + "\n")
    else:
        case = json.load(sys.stdin)
        sys.stdout.write(json.dumps(answer(case), ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
