#!/usr/bin/env python3
"""
Write manifest.json: the version (file VERSION) and the SHA-256 of every file the student package gets inside
Judge/, the managed package files outside Judge/ (the PDFs, a topic folder's Makefile and judge.bat, README.txt,
00_Mixed/README.txt, Guide.pdf, Progress.md, .vscode/: replaced on the students' computers when they change) and
the create-only files (the empty code file of every problem: added only when missing, never replaced).
Judge/updater.py on the students' computers compares this file with what they have.

  python3 tools/build_manifest.py            write manifest.json (run after changing core/, problems/, student/)
  python3 tools/build_manifest.py --check    exit 1 if manifest.json or a bundle is stale (used by CI)

It also writes bundles/<folder>.zip: every shipped file of one topic folder (problems/batch/<folder>/), so the
updater fetches a new topic in a few requests. A bundle is rewritten only when its content changes.

The package layout (one folder per problem; the Mixed sets in 00_Mixed/M01 ...) is in tools/layout.py.

Format:
  {"version": "4.0.0",
   "sources": {"problems/": "problems/", "": "core/"},        Judge/ path prefix -> repo folder
   "files": {"judge.py": "<sha256>", "problems/batch/04_Digits_and_Number_Bases/1/01.in": "<sha256>", ...},
   "managed": {"04_Digits_and_Number_Bases/Problems_04_Digits_and_Number_Bases.pdf": ["<sha256>", "student/04_Digits_and_Number_Bases/Problems_04_Digits_and_Number_Bases.pdf"],
               "04_Digits_and_Number_Bases/05/05_<Title>.pdf": ["<sha256>", "student/04_Digits_and_Number_Bases/05/05_<Title>.pdf"],
               "04_Digits_and_Number_Bases/Makefile": ["<sha256>", "student/set_files/Makefile"], ...},
   "create_only": {"04_Digits_and_Number_Bases/05/04-05.cpp": ["<sha256>", "student/set_files/template.cpp"],
                   "00_Mixed/M01/3/M01-3.cpp": ["<sha256>", "student/set_files/template.cpp"], ...},
   "bundles": {"bundles/04_Digits_and_Number_Bases.zip": {"sha256": "<sha256>", "prefix": "problems/batch/04_Digits_and_Number_Bases/"}, ...},
   "moves": {"<sha256 of an earlier release's problems.json>": [["04_Digits_and_Number_Bases/05/04-05.cpp", "05_One_Dimensional_Arrays/07/05-07.cpp"], ...]}}

"moves": tools/moves/problems_<v>.json is the problems.json of release <v> (exact bytes). A problem is the same
problem when its English title is the same (RENAMED maps an old title to a new one), so its code file goes to the
problem's new folder; a problem replaced by a new problem (tools/replaced.json, if any) goes to
<the slot's topic folder>/old/<n>_<Title>.cpp; any other problem no longer in a topic goes to
<its old topic folder>/old/<n>_<Title>.cpp. Judge/updater.py follow_moves() applies them once.
tools/moves/ holds the three problems.json that students had before 4.0 (1.0, 2.x, 3.x: dirs Topic_K/N, code files
Topic_K/N.cpp); their moves take a written Topic_3/5.cpp to 03_Primes_and_Divisors/05/03-05.cpp. Save the
problems.json of every later release there too when a release moves, replaces or re-titles problems.
A re-titled problem's old PDF needs no list: the updater retires a managed PDF that the new manifest dropped when
its bytes are still the installed ones.

"retired" (tools/retired.json): the old topic folders' managed files (Topic_K/Makefile, judge.bat, Topic_K.pdf) with
the SHA-256 of every version a manifest on GitHub ever listed (made from the git history of manifest.json). The
updater's one-time tidy of an old Topic_K folder moves such a file to Judge/.backup/_package/ only when its bytes
are one of these.

Format 3 (C1_PRACTICE 4.0, the Topic_K -> one-folder-per-problem move; the same scheme as C2_PRACTICE 4.0 had before
its first release): updaters before 4.0 reject the new folder names, so
  - "full_v4" is the real manifest above (read by the 4.0 updater, installed as Judge/manifest.json);
  - "full" is a bootstrap view for the 3.x updaters: every Judge/ file, only the package files their path rules
    accept, no moves / retired, and "bootstrap": true;
  - the top level is the legacy view for the updaters before 3.0 (one file per request; tools/legacy_manifest.json
    is the last release they understood, 2.2): its unchanged entries plus the new judge.py and updater.py, and
    "bootstrap": true.
An old judge installs its view, restarts with the new judge.py, which sees "bootstrap" and installs "full_v4" at once.
"""
import hashlib
import json
import re
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout  # noqa: E402
import bot_index  # noqa: E402     tools/bot_index.py: the problem list of the teacher's bot

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(REPO, "manifest.json")
SOURCES = {"problems/": "problems/", "": "core/"}
SKIP_NAMES = {"__pycache__", ".DS_Store", "progress.json", "progress.json.tmp", ".update_check"}
SKIP_SUFFIXES = (".pyc",)
BUNDLES = "bundles"
STALE = []                                  # bundles that --check found out of date


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def version():
    with open(os.path.join(REPO, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def shipped(dirpath, names):
    """Names in dirpath that go into the package: not the big tests gen.py rebuilds on the student's computer
    (manifest.json of the problem: in_file / out_file false), which judging in the repo may have created."""
    skip = set()
    p = os.path.join(dirpath, "manifest.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            for t in json.load(f)["tests"]:
                if not t["in_file"]:
                    skip.add(t["name"] + ".in")
                if not t["out_file"]:
                    skip.add(t["name"] + ".out")
    return [n for n in names if n not in SKIP_NAMES and n not in skip and not n.endswith(SKIP_SUFFIXES)
            and not n.startswith(".")]


def judge_files():
    """Every file of Judge/ as (Judge-relative path, repo-relative path), both with '/' separators."""
    out = []
    for prefix, repo_dir in SOURCES.items():
        top = os.path.join(REPO, repo_dir)
        for dirpath, dirnames, filenames in os.walk(top):
            dirnames[:] = sorted(shipped(dirpath, dirnames))
            for name in sorted(shipped(dirpath, filenames)):
                rel = os.path.relpath(os.path.join(dirpath, name), top).replace(os.sep, "/")
                out.append((prefix + rel, repo_dir + rel))
    return sorted(out)


def load_sets():
    with open(os.path.join(REPO, "problems", "batch", "sets.json"), encoding="utf-8") as f:
        return json.load(f)


def load_problems():
    with open(os.path.join(REPO, "problems", "batch", "problems.json"), encoding="utf-8") as f:
        return json.load(f)


def set_files():
    """Create-only files (the empty code file of every problem) as (package path, repo-relative source path)."""
    return [(layout.code_path(s, i), "student/set_files/template.cpp")
            for s in load_sets() for i in range(1, len(s["problems"]) + 1)]


def problem_pdfs():
    """Every problem's own PDF as (package path, repo-relative source path); it must exist in student/."""
    meta = load_problems()
    out = []
    for s in load_sets():
        for i, pid in enumerate(s["problems"], 1):
            rel = layout.pdf_path(s, i, meta[str(pid)]["en"])
            if not os.path.exists(os.path.join(REPO, "student", *rel.split("/"))):
                raise SystemExit(f"missing student/{rel}: run C1_PRACTICE_SRC build.py all")
            out.append((rel, "student/" + rel))
    return out


def managed_files():
    """Managed package files outside Judge/ as (package path, repo-relative source path). A problem folder holds
    exactly its code file and its PDF: Makefile and judge.bat exist in the topic / Mixed-set folders only."""
    out = []
    sets = load_sets()
    for name in ("README.txt", "Guide.pdf", "Progress.md", ".vscode/tasks.json", ".vscode/settings.json") + (
            (layout.MIXED_README,) if any(layout.mixed(s) for s in sets) else ()):
        if os.path.exists(os.path.join(REPO, "student", *name.split("/"))):
            out.append((name, "student/" + name))
    for s in sets:
        d = layout.folder(s)            # 04_Digits_and_Number_Bases, 00_Mixed/M01
        n = len(s["problems"])
        out.append((f"{d}/Makefile", "student/set_files/Makefile" + ("" if n == 20 else f"_{n}")))
        out.append((f"{d}/judge.bat", "student/set_files/judge.bat"))
        pdf = layout.topic_pdf_path(s)
        if os.path.exists(os.path.join(REPO, "student", *pdf.split("/"))):
            out.append((pdf, "student/" + pdf))
    return out + problem_pdfs()


def with_hashes(pairs):
    return {rel: [sha256_file(os.path.join(REPO, src)), src] for rel, src in pairs}


def zip_members(path):
    """{member name: sha256} of a zip, or None when it is missing or broken."""
    try:
        with zipfile.ZipFile(path) as z:
            return {i.filename: hashlib.sha256(z.read(i)).hexdigest() for i in z.infolist()}
    except (OSError, zipfile.BadZipFile):
        return None


def write_zip(path, members):
    """Deterministic zip of (Judge/ path, repo path) pairs: fixed dates and modes, sorted names."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel, src in sorted(members):
            info = zipfile.ZipInfo(rel, date_time=(2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(os.path.join(REPO, src), "rb") as f:
                z.writestr(info, f.read())
    os.replace(tmp, path)


def bundles(pairs, files, write):
    """One bundle per problem folder problems/batch/<folder>/, rewritten only when its content changed."""
    groups = {}
    for rel, src in pairs:
        parts = rel.split("/")
        if len(parts) >= 4 and parts[0] == "problems" and parts[1] == "batch":
            groups.setdefault(parts[2], []).append((rel, src))
    out = {}
    for folder, members in sorted(groups.items()):
        name = f"{BUNDLES}/{folder}.zip"
        path = os.path.join(REPO, BUNDLES, folder + ".zip")
        if zip_members(path) != {rel: files[rel] for rel, _ in members}:
            if not write:
                STALE.append(name)
                continue
            write_zip(path, members)
        out[name] = {"sha256": sha256_file(path), "prefix": f"problems/batch/{folder}/"}
    return out


MOVES = os.path.join(REPO, "tools", "moves")
RETIRED_FILE = os.path.join(REPO, "tools", "retired.json")
LEGACY = os.path.join(REPO, "tools", "legacy_manifest.json")   # the last release the updaters before 3.0 understood
BOOTSTRAP = ("judge.py", "updater.py")      # what an old updater must take so that the new updater does the rest
OLD_SET_FILE = re.compile(r"^Topic_[0-9]+/[0-9]+\.cpp$")       # path rules of the updaters before 4.0
OLD_MANAGED_FILE = re.compile(r"^(Topic_[0-9]+/(Makefile|judge\.bat|Topic_[0-9]+\.pdf)|Guide\.pdf|README\.txt"
                              r"|Progress\.md|\.vscode/(tasks|settings)\.json)$")
RENAMED = {                         # old English title -> new title, if a problem is renamed between releases
}
MERGED = {13: 12}                   # a topic that no longer exists -> the topic that took its problems (4.1: Maps and
                                    # Sets went into 12 Managing Data with Arrays); its dropped problems park in that old/
REPLACED_FILE = os.path.join(REPO, "tools", "replaced.json")   # old English title -> "NN_Name/n" (C1_PRACTICE_SRC bank/)


def moves(now=None, replaced=None, folder=MOVES):
    """{sha256 of an earlier problems.json: [[from, to], ...]} for every file in tools/moves/ (code file paths)."""
    if now is None:
        now = load_problems()
    here = {e["en"]: layout.entry_code_path(pid, e) for pid, e in now.items()}
    folders = {s["set"]: layout.folder(s) for s in load_sets()}

    def old_code_path(pid, e):        # before 4.0: Topic_3/5.cpp
        return e["dir"] + ".cpp" if e["dir"].startswith("Topic_") else layout.entry_code_path(pid, e)

    def old_folder(pid, e):           # the topic folder (today's name) where a dropped problem's file is parked
        d = e["dir"].split("/")[0]
        k = int(pid) // 100
        if d.startswith("Topic_") or k in MERGED:
            return folders.get(MERGED.get(k, k), d)
        return layout.dir_folder(d)
    if replaced is None:
        replaced = {}
        if os.path.exists(REPLACED_FILE):
            with open(REPLACED_FILE, encoding="utf-8") as f:
                replaced = json.load(f)
    out = {}
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        path = os.path.join(folder, name)
        with open(path, encoding="utf-8") as f:
            old = json.load(f)
        pairs = []
        for pid, e in sorted(old.items(), key=lambda kv: kv[1]["dir"]):
            src, title = old_code_path(pid, e), RENAMED.get(e["en"], e["en"])
            n = int(e["dir"].split("/")[1])
            if title in here:
                if here[title] != src:
                    pairs.append([src, here[title]])
            elif title in replaced:                 # its slot holds a new problem: park it in that topic's old/
                pairs.append([src, f"{layout.dir_folder(replaced[title].split('/')[0])}/old/{layout.old_name(n, e['en'])}"])
            else:
                pairs.append([src, f"{old_folder(pid, e)}/old/{layout.old_name(n, e['en'])}"])
        out[sha256_file(path)] = pairs
    return out


def retired():
    with open(RETIRED_FILE, encoding="utf-8") as f:
        return json.load(f)


def bootstrap_view(full):
    """What the 3.x updaters read ("full"): every Judge/ file (so they install the 4.0 judge and updater), only the
    package files their path rules accept, and "bootstrap": true so the new updater adds the rest at once."""
    view = dict(full)
    view["managed"] = {k: v for k, v in full["managed"].items() if OLD_MANAGED_FILE.match(k)}
    view["create_only"] = {k: v for k, v in full["create_only"].items() if OLD_SET_FILE.match(k)}
    view.pop("moves", None)
    view.pop("retired", None)
    view["bootstrap"] = True
    return view


def legacy_view(full):
    """The top level: what the updaters before 3.0 (one file per request) act on: the legacy release's entries that
    did not change, plus the new judge.py and updater.py; "bootstrap": true."""
    with open(LEGACY, encoding="utf-8") as f:
        base = json.load(f)

    def unchanged(old, new):
        return {rel: spec for rel, spec in old.items() if new.get(rel) == spec}

    files = unchanged({rel: sha for rel, sha in base["files"].items() if rel not in BOOTSTRAP}, full["files"])
    files.update({rel: full["files"][rel] for rel in BOOTSTRAP})
    return {"version": base["version"], "sources": SOURCES, "files": files,
            "managed": unchanged(base["managed"], full["managed"]),
            "create_only": unchanged(base["create_only"], full["create_only"]), "bootstrap": True}


def build(write=True):
    pairs = judge_files()
    files = {rel: sha256_file(os.path.join(REPO, src)) for rel, src in pairs}
    full = {"version": version(), "sources": SOURCES, "files": files, "managed": with_hashes(managed_files()),
            "create_only": with_hashes(set_files()), "bundles": bundles(pairs, files, write), "moves": moves(),
            "retired": retired()}
    return dict(legacy_view(full), full=bootstrap_view(full), full_v4=full)


def installed(manifest):
    """The part of a manifest that the 4.0 updater installs (and writes as Judge/manifest.json)."""
    return manifest.get("full_v4", manifest.get("full", manifest))


def dumps(manifest):
    return json.dumps(manifest, indent=0, sort_keys=True) + "\n"


def main():
    check = "--check" in sys.argv[1:]
    manifest = build(write=not check)
    text = dumps(manifest)
    if check:
        if STALE:
            print("bundles are stale (" + ", ".join(STALE[:3]) + "): run  python3 tools/build_manifest.py  and commit.")
            return 1
        try:
            with open(MANIFEST, encoding="utf-8") as f:
                current = f.read()
        except OSError:
            current = ""
        if current != text:
            print("manifest.json is stale: run  python3 tools/build_manifest.py  and commit it.")
            return 1
        full = installed(manifest)
        print(f"manifest.json is up to date (v{full['version']}, {len(full['files'])} files).")
        if bot_index.stale():                   # the bot's problem list (bot_index.json, not in the manifest)
            print("bot_index.json is stale: run  python3 tools/build_manifest.py  and commit it.")
            return 1
        return 0
    with open(MANIFEST, "w", encoding="utf-8") as f:
        f.write(text)
    full = installed(manifest)
    print(f"Wrote manifest.json: v{full['version']}, {len(full['files'])} files in Judge/, "
          f"{len(full['managed'])} managed and {len(full['create_only'])} create-only package files, "
          f"{len(full['bundles'])} bundles, moves from {len(full['moves'])} earlier releases.")
    bot_index.write()                           # the bot's problem list, with this VERSION (tools/bot_index.py)
    print("bot_index.json: up to date for v" + full["version"] + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
