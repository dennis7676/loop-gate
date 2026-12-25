"""Judge a loop design against a fixed list of questions. A verdict needs evidence."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

import settings

HERE = Path(__file__).resolve().parent
VERDICTS = ("pass", "fail", "na")
STAGES = {"design": ("design", "message", "llm"),
          "after": ("design", "message", "llm", "after")}
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}")


def checklist():
    rows = json.loads((HERE / "checklist.json").read_text(encoding="utf-8"))
    ids = [row["id"] for row in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate checklist id.")
    return rows


def blank(name):
    return {"loop": name, "purpose": "",
            "items": {row["id"]: {"verdict": "", "evidence": ""} for row in checklist()}}


def judge(sheet, stage="design"):
    """Return rows of (number, id, verdict, note) and the counts. Rows are never dropped."""
    items = sheet.get("items") if isinstance(sheet, dict) else None
    if not isinstance(items, dict):
        raise ValueError("The sheet needs an items object.")
    rows = checklist()
    unknown = sorted(set(items) - {row["id"] for row in rows})
    if unknown:
        raise ValueError("Unknown item: " + ", ".join(unknown))
    out = []
    counts = {"pass": 0, "fail": 0, "na": 0}
    for number, row in enumerate(rows, 1):
        if row["group"] not in STAGES[stage]:
            continue
        entry = items.get(row["id"])
        note = ""
        if not isinstance(entry, dict):
            verdict, note = "fail", "row missing"
        else:
            verdict = str(entry.get("verdict", "")).strip().lower()
            evidence = str(entry.get("evidence", "")).strip()
            if verdict not in VERDICTS:
                verdict, note = "fail", "no verdict"
            elif verdict == "pass" and not evidence:
                verdict, note = "fail", "pass without evidence"
            elif verdict == "na" and not evidence:
                verdict, note = "fail", "n/a without a reason"
        counts[verdict] += 1
        out.append((number, row["id"], verdict, note))
    return out, counts


def report(sheet, stage="design", lang="en"):
    rows, counts = judge(sheet, stage)
    titles = {row["id"]: row[lang]["title"] for row in checklist()}
    print("Loop %s | stage %s" % (json.dumps(sheet.get("loop", ""), ensure_ascii=False), stage))
    print(" # | Item | Verdict | Note")
    for number, key, verdict, note in rows:
        shown = "FAIL" if verdict == "fail" else verdict
        print("%2d | %s | %s | %s" % (number, titles[key], shown, note or "-"))
    print("Pass %d/%d | Fail %d | N/A %d" % (counts["pass"], len(rows), counts["fail"], counts["na"]))
    failed = [str(number) for number, _, verdict, _ in rows if verdict == "fail"]
    if failed:
        print("Not ready. Fix rows " + ", ".join(failed) + " and judge again.")
    elif stage == "design":
        print("Ready to register. After you register, run check --after.")
    else:
        print("Registered and confirmed.")
    return not failed


def questions(lang):
    for number, row in enumerate(checklist(), 1):
        text = row[lang]
        print("%2d | %s | %s | %s" % (number, row["id"], row["group"], text["title"]))
        print("     " + text["ask"])
        print("     " + text["evidence"])


def sheet_path(cfg, name):
    if not name or not NAME.fullmatch(name):
        raise ValueError("Use letters, digits, dot, dash or underscore for the loop name.")
    return Path(cfg["directory"]) / (name + ".json")


def load_sheet(path):
    return json.loads(path.read_text(encoding="utf-8"))


def new(cfg, name):
    path = sheet_path(cfg, name)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        json.dump(blank(name), stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print("Created " + path.name + " with %d rows. Fill verdict and evidence for each row." % len(checklist()))


def listing(cfg, lang):
    folder = Path(cfg["directory"])
    found = sorted(p for p in folder.glob("*.json") if p.is_file() and not p.is_symlink())
    print("Loop | Design | After")
    for path in found:
        try:
            sheet = load_sheet(path)
            cells = []
            for stage in ("design", "after"):
                _, counts = judge(sheet, stage)
                cells.append("ready" if not counts["fail"] else "%d to fix" % counts["fail"])
        except (ValueError, OSError):
            cells = ["unreadable", "unreadable"]
        print("%s | %s | %s" % (path.stem, cells[0], cells[1]))
    print("Sheets %d" % len(found))


def example():
    lang = settings.read(settings.DEFAULTS)["language"]
    report(load_sheet(HERE / "example.json"), "design", lang)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["setup", "config", "example", "questions", "new", "check", "list"])
    parser.add_argument("--directory")
    parser.add_argument("--name")
    parser.add_argument("--file")
    parser.add_argument("--after", action="store_true")
    parser.add_argument("--lang", choices=["en", "ko"])
    args = parser.parse_args()
    if args.command == "example":
        example()
        return 0
    if args.command == "setup":
        settings.setup(args.directory)
        return 0
    if args.command == "questions":
        questions(args.lang or settings.read(settings.DEFAULTS)["language"])
        return 0
    if args.command == "check" and args.file:
        lang = args.lang or settings.read(settings.DEFAULTS)["language"]
        ready = report(load_sheet(Path(args.file)), "after" if args.after else "design", lang)
        return 0 if ready else 1
    cfg = settings.load(args.directory)
    lang = args.lang or cfg.get("language", "en")
    if lang not in ("en", "ko"):
        raise ValueError("Set language to en or ko.")
    if args.command == "config":
        print(json.dumps(cfg, ensure_ascii=False, indent=2))
    elif args.command == "list":
        listing(cfg, lang)
    elif args.command == "new":
        new(cfg, args.name)
    else:
        ready = report(load_sheet(sheet_path(cfg, args.name)), "after" if args.after else "design", lang)
        return 0 if ready else 1
    return 0


if __name__ == "__main__":
    try:
        code = main()
    except (ValueError, OSError, TypeError, AttributeError, KeyError) as exc:
        sys.exit("Check the sheet and the configuration before retrying. " + str(exc))
    sys.exit(code)
