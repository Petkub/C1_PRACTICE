# C1_PRACTICE: POSN Camp 1 Topic Practice Judge

A terminal judge that students run on their own machines to practice for the POSN Computer Olympiad Camp 1,
organised by topic: 12 topics of 12-25 problems (easy to hard; 4.1 = C1_EASY Phase 2: 275 problems, topics 12 and 13
merged into "12 Managing Data with Arrays"). Since 4.0 the student package has one folder per
problem, like C2_PRACTICE: `03_Primes_and_Divisors/05/03-05.cpp` + `05_<EnglishTitle>.pdf` (names in `tools/layout.py`). In the judge, the data files and
options keep the C1_MOCK names (`sets.json`, `--set K`): a "set" here is a topic.
Sibling repos `C1_MOCK` (Camp 1 mock exams) and `C2_MOCK` (Camp 2) share the same judge; fix shared bugs in all three.

**Solutions never go in this repo** (it is public: GitHub raw serves the updates). Problem sources, official
solutions, generators and the solution book live in the teacher-only folder `C1_PRACTICE_SRC/` next to this repo
(`python3 build.py check T3/5`, `python3 build.py all` exports test data, problems.json, sets.json and PDFs here).
Today it judges batch problems (`judge.py`). We are adding interactive and communication problems,
and it updates itself from this GitHub repo so bugs can be fixed without re-sending zip files.

## Hard constraints (never break these)

1. **Python 3.7+ standard library only.** No pip packages. Students have Python and g++, nothing else.
2. **Student machines run Windows, macOS and Linux.** Every change must work on all three.
   Use `os.name == "nt"` guards like `judge.py` does. Never assume `/tmp`, `fork`, `resource`, or bash.
3. **Never touch student code.** The updater writes only files listed in `manifest.json`: inside `Judge/`,
   plus the managed package files students do not edit (PDFs, Makefile, judge.bat, READMEs, `.vscode/`) and
   missing code files `<topic>/<NN>/<KK>-<NN>.cpp`. It never overwrites or deletes a student's `.cpp` or
   `progress.json`; the only thing it does with a written `.cpp` is move it once to follow its problem
   (`moves`, by English title; a replaced problem's file to `<topic>/old/`; the 4.0 move from `Topic_K/N.cpp`).
4. **Never delete files the updater does not own.** No "wipe and reinstall" step, ever.
5. **Fail safe.** If the network is down, slow (>2 s), or a hash does not match, keep the current
   version and continue silently. A broken update must never stop a student from judging.
6. **Do not change the existing look.** New commands reuse `Style`, `box`, `rule`, `bar`, `compile_source`
   and the scoring functions from `judge.py` so everything feels the same (verdict table, score bar).
7. **Output is English, ASCII-safe.** Keep the `--ascii` and `--no-color` fallbacks working.

## Repo layout

```
C1_PRACTICE/
  CLAUDE.md
  core/                         # what students get inside Judge/
    judge.py                    # batch judge (existing, keep working)
    interactive_judge.py        # interactive problems (prototype exists)
    communication_judge.py      # TODO: IOI-style manager + stub
    updater.py                  # self-update from GitHub (manifest + SHA-256), see below
    include/bits/stdc++.h       # macOS fallback header
  problems/
    batch/<topic>/N/*.in|out, gen.py, manifest.json   # <topic> = 03_Primes_and_Divisors; see "Compact test data"
    batch/problems.json         # problem bank: id -> title, en, tier, dir (<topic>/N), samples, optional ml (MB)
    batch/sets.json             # topic K -> dir, level_th, level_en, list of its problem ids (id = 100*K + N)
    interactive/<name>/{problem.json, interactor.cpp, tests/NN.in}
    communication/<name>/{problem.json, manager.cpp, stub/, tests/}
  student/                      # student-side files outside Judge/ (copied by build_dist.py)
    README.txt, .vscode/, <topic>/Problems_<topic>.pdf, <topic>/<NN>/<NN>_<Title>.pdf
    set_files/{Makefile, judge.bat, template.cpp}   # Makefile, judge.bat in every topic folder; template.cpp (empty)
                                                    # -> <topic>/<NN>/<KK>-<NN>.cpp
  samples/                      # known-verdict programs used as regression tests
    batch/primes_ok.cpp, primes_offbyone.cpp, primes_loop.cpp, primes_crash.cpp, primes_syntax.cpp
    interactive/guess_ok.cpp, guess_noflush.cpp, guess_linear.cpp, guess_crash.cpp
    expected.json               # {"batch/primes_ok.cpp": {"problem": "3-1", "verdict": "AC", "score": 100}, ...}
                                # (since 4.1 the primes_* samples solve 3-1 Is It Prime?; primes_range_ok.cpp is 3-5)
                                # verdict: AC/WA/TLE/RE/MLE/CE (first failing test); "score" optional (runs all tests)
  tools/
    build_manifest.py           # writes manifest.json (VERSION + SHA-256 of every file in Judge/); --check for CI
    update_problem_manifest.py  # refreshes problems/batch/<topic>/N/manifest.json after adding tests; --check --all in CI
    build_dist.py               # builds the student zip (C1_Practice/ layout with Judge/ and the problem folders)
    layout.py                   # the package's names; judge.py / updater.py hold the same rules (regression compares)
    moves/problems_<v>.json     # problems.json of earlier releases (1.0, 2.2, 3.3: Topic_K); files follow by title
    retired.json                # every shipped version of Topic_K/{Makefile, judge.bat, Topic_K.pdf}
    legacy_manifest.json        # the last manifest the updaters before 3.0 read (never edit)
  tests/
    run_regression.py           # runs every sample, compares verdicts with expected.json
  .github/workflows/ci.yml      # matrix: windows-latest, macos-latest, ubuntu-latest
  VERSION                       # e.g. 1.0; bump it with every change students should get
  manifest.json                 # generated by build_manifest.py, committed, served by GitHub raw; do not edit by hand
```

Student-side layout (what `build_dist.py` produces): `C1_Practice/Judge/` = `core/` + `problems/`, and per topic
`C1_Practice/03_Primes_and_Divisors/{Problems_03_Primes_and_Divisors.pdf, Makefile, judge.bat, 01/ ... 20/}`; a
problem folder holds exactly its code file (`05/03-05.cpp`, the student's) and its PDF. Programs compile in
`Judge/.build/`. The judge finds the problem from the file name (`03-05.cpp`) or its folder. The repo layout is **not** the student layout.
`judge.py` finds batch data in the first existing of `Judge/problems/batch/` (student package),
`../problems/batch/` (repo, run from `core/`) and `Judge/tests/` (older zips, JSON files next to judge.py).

## Compact test data (same mechanism as C2_MOCK)

- Each problem folder has a per-problem `manifest.json` (not the updater's `manifest.json`) listing every test with
  the SHA-256 of its input and of its normalized output, and `gen.py` when some tests are not shipped.
  Tests bigger than 64 KB are not shipped (`"in_file": false`): `judge.py` rebuilds them with `gen.py` the first time
  the problem is judged and checks their SHA-256. Outputs bigger than 64 KB (`"out_file": false`) are compared by hash.
  `C1_PRACTICE_SRC/build.py all` writes all of this; gen.py must stay Python 3.7 compatible and deterministic.
- Judging in the repo (`python3 core/judge.py ...`) can write those big inputs into `problems/batch/`. Never commit
  them; `build_dist.py` and `build_manifest.py` leave them out. The regression test rebuilds every big test in a
  temporary package and checks the hashes.

## Judging rules (batch)

- Compile: `g++ -O2 -std=c++17 -Wall -Wno-sign-compare -Wno-char-subscripts` (Windows: `-static`, 256 MB stack).
  Warnings are shown after "Compiled" (a count in set mode); they do not change the verdict.
- Limits: time `--tl` (default 1 s, hard kill at 2x+0.5 s), memory `--ml` (default 64 MB, the statements;
  `"ml"` in `problems.json` per problem). Memory = the program's peak resident size, read every millisecond while
  it runs (`/proc/<pid>/status VmHWM` on Linux, `proc_pid_rusage` on macOS, `GetProcessMemoryInfo` after exit on
  Windows); `ru_maxrss` of the child (`exited_peak`) only as a last check after the exit, because it includes the
  judge's own Python image before exec: used when it is clearly above the judge's own peak and above the readings
  (a program can grow after the last reading). On macOS the reading is `max(ri_phys_footprint,
  ri_lifetime_max_phys_footprint)`; never compare it with `ri_resident_size`, which counts shared pages too (that
  check threw away nearly every reading and made a 200 MB program AC now and then on CI).
  Verdicts in order: MLE, TLE (killed), WA (output over 64 MB), RE (exit code != 0), TLE (slow), AC/WA.
- The last 8 KB of the program's stderr are kept; after an RE the last 5 lines are shown (exception text, assert).
- Samples for the regression suite: `*_mle.cpp`, `*_throw.cpp`, `*_warn.cpp` next to the AC/WA/TLE/RE/CE ones.

## Interactive protocol (already implemented, keep compatible)

- Interactor is called as `interactor <input-file> <output-file>` and talks to the student on stdin/stdout.
- Exit code: `0` OK, `1` Wrong Answer, `2` Presentation Error (treated as WA), `3` judge failure.
  One line on stderr is the message shown to the student. This matches testlib.
- The judge relays the pipes and records the conversation, so failures show a `you` / `judge` transcript.
- A student program that hangs while the judge waits gets a flush hint
  (`cin.tie(0); ios::sync_with_stdio(0);` disables the automatic flush; the course template has it).
- Times are wall-clock on the student's machine: fine for practice, not for ranking.

## Communication problems (next, design before coding)

Manager process + one or more student processes linked by pipes, with a stub/grader header the
student includes. Reuse the pipe relay and transcript code from `interactive_judge.py`.
Propose the design and wait for approval before writing it.

## Self-update (implemented: `core/updater.py`, hooks in `judge.py`)

- Hosting is GitHub raw: `https://raw.githubusercontent.com/Petkub/C1_PRACTICE/main/` is the one
  constant (`BASE_URL` in `updater.py`; `REPO` differs between C1_PRACTICE and C2_MOCK). HTTPS only; the env var
  `JUDGE_UPDATE_URL` may point at `http://127.0.0.1:PORT/` for tests. `JUDGE_NO_UPDATE=1` disables checks
  (set by the regression tests and by the judge when it restarts after an update).
- `judge.py` is the entry point students already have (Makefile, judge.bat, VS Code tasks), so there is no
  separate launcher: `judge.py` imports `updater.py`, calls `updater.check()` at start-up (at most once every 10 minutes,
  stamp file `Judge/.update_check`), and after an update re-runs itself with the same arguments.
- `check()`: fetch `manifest.json` (2 s timeout) -> compare hashes (files whose hash equals the installed
  `Judge/manifest.json` entry are trusted without re-reading; `--update` re-hashes everything) -> download the
  changed files into `Judge/.update_tmp/` -> verify every SHA-256, `compile()` every `.py`, run the new
  `judge.py --help` -> only then `os.replace` them in (data first, `judge.py` last), old files to `Judge/.backup/`
  -> write the new `Judge/manifest.json`. Any failure: remove the temp folder, keep the current version, silent.
- Paths: only `Judge/`-relative, no absolute, no `..`, no `\`, no leading `.`, never `manifest.json` /
  `progress.json`. Outside `Judge/` only two kinds, each matched by a strict regex in `updater.py`:
  *managed* files students do not edit (`<topic>/Problems_<topic>.pdf`, `<topic>/<NN>/<NN>_<Title>.pdf`, the topic
  folder's `Makefile` and `judge.bat`, `README.txt`, `Guide.pdf`, `Progress.md`, `.vscode/*.json`) are replaced
  when their hash changes (old copy in `Judge/.backup/_package/`); *create-only* files (`<topic>/<NN>/<KK>-<NN>.cpp`)
  are added only when missing. A `.cpp` can never be managed. Nothing is ever deleted (a re-titled problem's old
  PDF is retired to `Judge/.backup/_package/` only when its bytes are the installed ones).
- Only a strictly newer version is installed (version_key: 4.10 > 4.9, 4.0 = 4.0.0).
- Format 3 (4.0, the move from `Topic_K`): the top level is the legacy view for the updaters before 3.0, `full` a
  bootstrap view for the 3.x updaters (their path rules reject the new folders), `full_v4` the real manifest. An
  old judge installs its view (new judge.py + updater.py, `"bootstrap": true`), restarts, and the new judge's
  `finish_bootstrap()` installs `full_v4` at once; then `follow_moves()` moves the written `Topic_K/N.cpp` files
  (`tools/moves/`) and `tidy_old_folders()` removes an old folder only when nothing of the student's is left (shipped
  files, by `retired` hashes, go to `Judge/.backup/_package/`), else writes `README_MOVED.txt`. Only an empty file or
  the exact template (its `#include <bits/stdc++.h>` / `using namespace std;` lines + the untouched main()) is a
  starter (`is_starter`, strict since 4.2.1: a comment or function above main() is the student's code). Regression
  "From the Topic_K layout" updates real 3.3, 2.2 and 1.0 packages built from git (CI checks out the full history),
  with written files in kept, re-numbered, other-topic (13 -> 12, 4.1) and removed (-> old/) problems.
- Only an installed package updates (`Judge/judge.py` and `Judge/manifest.json` exist); `core/` in the repo never.
- `--update` forces a check and prints the result; `--no-update` skips it; the header box shows `Judge vX.Y`
  (from `Judge/manifest.json`). Recovery when `judge.py` itself is broken: `python3 ../Judge/updater.py`.
- Manifest format (version in `tools/build_manifest.py`): `version`, `sources` (Judge/ prefix -> repo folder),
  `files` (Judge/ path -> sha256), `managed` and `create_only` (package path -> [sha256, repo path]).
- Speed: GitHub raw answers one file in about 0.3 s, so an updater that fetches files one
  by one needs minutes for a new set of problems (v3.0 of C1_PRACTICE: ~1,950 files, ~11 minutes, and one slow
  request aborted all of it). The updater therefore downloads in parallel (`WORKERS`), retries each file (`TRIES`),
  fetches one `bundles/<folder>.zip` per problem folder when it needs many of its files (every member is still
  checked against its own sha256 in `files`), and prints "Downloading ..." for big updates.
  `build_manifest.py` writes the bundles (deterministic zips, rewritten only when their content changes) and
  `manifest.json` lists them under `bundles`. Commit `bundles/` with the manifest.
- Legacy view (since the fast updater): `tools/legacy_manifest.json` is the last manifest the one-file-at-a-time
  updaters understood. The top level of `manifest.json` is a legacy view (that release's unchanged entries plus
  the new `judge.py` and `updater.py`). Since 4.0 the real manifest is `full_v4` and `full` is a bootstrap view
  (format 3, below/above); the updater writes the `full_v4` part as `Judge/manifest.json`. Keep `legacy_manifest.json`; never edit
  it. The regression test "From the Topic_K layout" updates real 3.3 and 2.2 packages built from git (their own old updaters).

## Releasing a change to students

1. Make the change, add a sample/test, run `python3 tests/run_regression.py`.
2. Bump `VERSION`, run `python3 tools/build_manifest.py`, commit both with the change, push.
   CI fails if `manifest.json` is stale. Students get the new files on their next judge run (GitHub raw caches
   for up to 5 minutes; a forced `--update` adds `?t=<time>` to every URL to skip that cache).
3. For new students: `python3 tools/build_dist.py` and publish `dist/C1_Practice.zip` (GitHub Release).

## Commands

```
python3 tests/run_regression.py          # must pass before every commit
python3 tools/build_manifest.py          # after changing anything under core/, problems/ or student/ (and bump VERSION)
python3 tools/build_manifest.py --check  # CI: fails if manifest.json is stale
python3 tools/build_dist.py              # build dist/C1_Practice/ + dist/C1_Practice.zip (--out DIR, --no-zip)
python3 core/judge.py samples/batch/primes_ok.cpp 3-1      # judge one file from the repo (topic 3, problem 1)
python3 core/interactive_judge.py guess samples/interactive/guess_ok.cpp
```

## Working rules for Claude Code

- Before changing `judge.py`, run the regression tests; after changing it, run them again.
- Add a sample program + expected verdict for every new behaviour or bug fix.
- Keep functions small and readable, in the same style as `judge.py`. No new dependencies.
- If a change cannot be verified on Windows locally, say so and rely on the CI matrix.
- Ask before: changing the manifest format, the exit-code protocol, or the safety rules of the updater.
