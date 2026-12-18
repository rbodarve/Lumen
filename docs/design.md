# Lumen design (v1, 2026-09-19)

An offline desktop app for self-study, with one curriculum per folder in content/: AI/ML engineering (12+1 weeks), DeepLearning.AI (24 weeks) and the NU CS degree subjects (57 weeks).
**No AI inside the app. No network access at runtime.** Content is plain files; the app reads them.

## Folders
```
lumen/
  src/lumen/            app code (Python 3.12, PySide6)
    __main__.py         entry point: python -m lumen
    paths.py            project folders
    content.py          loads curriculum.yaml, resources.yaml, lessons + quiz/cards/exercises side files
    render.py           Markdown -> HTML (Pygments code, KaTeX math, no remote URLs)
    views.py            HTML pages (lesson, week, home, library, resource card, search, reports)
    study.py            quiz grading, SM-2, pace, streaks, weak topics (no Qt)
    checker.py          auto-checked exercises: learner file in work/, checks run in a separate process
    library.py          how to open each resource (PDF, HTML book, docs folder, notebook, transcript)
    search.py           FTS5 index in data/search.db (lessons, exercises, cards, quiz, library text)
    backup.py           personal backups + problem-report export
    db.py               SQLite (data/<curriculum>/lumen.db) with numbered migrations
    settings.py         app-wide settings in data/settings.json (theme, text size, exercise time limit, clock)
    themes.py           colour themes for the whole app (Metallic default, Follow Windows, Earth, Space, Ocean, Forest, Light, Dark)
    emblem.py           curriculum emblems: two letters across a broken metal ring (content/<id>/emblem.png)
    offline.py          blocks every http(s) request from the web view; opens web links in the browser
    ui/                 Qt widgets (start picker, main window, quiz, flashcards, pace dialog, settings dialog)
    assets/             lumen.css, katex/ (vendored, MIT)
  content/              course content (committed; original text only), one folder per curriculum:
    ai-ml-engineering/  the main course; dlai/ = DeepLearning.AI material (lessons written for weeks 1-6 so far)
                        nu-cs/ = the student's NU CS subjects: tools/nu_import.py copies the course files to
                        library/nu-cs/ (office files -> PDF), tools/nu_build_curriculum.py packs them into ~6 h weeks.
                        Java lessons have self-checked exercises (the checker runs Python only).
      resources.yaml      every source: role, license, local file, weeks
      curriculum.yaml     name, intro; per week: topics, ~6h core set (id + scope + hours), optional list
      week-01/NN-slug.md  lessons (YAML front matter + Markdown)
      week-01/NN-slug.quiz.yaml, .cards.yaml, .exercises.yaml   side files (see below)
  sources/              build_sources.py, fetch_transcripts.py, index.yaml (committed)
    text/ maps/ transcripts/   derived from copyrighted sources (git-ignored)
  library/ private-copies/     downloaded sources (git-ignored, personal use)
  data/<curriculum>/    lumen.db (personal progress), search.db (git-ignored); one pair per curriculum
                        The app opens on a picker (one tile per curriculum, with % finished and last done).
                        Its gear opens Settings; they apply to every curriculum and are saved in data/settings.json.
                        Each tile shows the curriculum's emblem.png; a new curriculum gets one from tools/make_emblems.py
                        (letters from `badge:` in its curriculum.yaml, else the first letters of two words of its name).
  work/                 your exercise files, one per auto-checked exercise (git-ignored)
  backups/              Study > Back up my data (git-ignored)
  tests/                pytest
  docs/                 design.md, progress.md
```

## Lesson file format
```markdown
---
id: w01-01-first-program        # unique, stable (used as the database key)
title: Your first Python program
week: 1
order: 1
minutes: 40                     # expected reading time
objectives: [run Python code, use print() and variables]
sources:                        # ids from resources.yaml + which part (+ optional PDF page for a one-click jump)
  - {id: think-python-3e, scope: "Chapter 1"}
  - {id: mml-book, scope: "7.1 Gradient descent", page: 236}
verified: false                 # set true once you've checked it against the sources
---
Markdown body. Inline math $a^2+b^2=c^2$, display math $$\sum_i x_i$$, fenced ```python code blocks.
```

Side files next to a lesson (all optional): `NN-slug.quiz.yaml` (mcq / multi / short questions),
`NN-slug.cards.yaml` (flashcards), `NN-slug.exercises.yaml` (id, title, minutes, prompt, hints[], solution,
optional starter + checks[{name, code}] for auto-checking; a check's code uses `student` (the learner's module)
and `output` (what their file printed) and fails by raising, e.g. `assert student.mean([2]) == 2, "..."`).
See content/ai-ml-engineering/week-01/00-welcome.* for working examples of all four files.

Internal links usable inside lesson Markdown (handled by the app, never go online):
`[MML ch. 7](lumen:open?id=mml-book&page=236)` opens a PDF at a page;
`[card](lumen:resource?id=chip-agents)` shows a resource card; `[lesson](lumen:lesson?id=w01-02-...)` jumps to a lesson.

## Database (SQLite, data/<curriculum>/lumen.db; one per curriculum)
Schema version in `PRAGMA user_version`; each migration is a numbered SQL block applied once.
- `lesson_progress(lesson_id PK, status, started_at, completed_at, seconds_spent)`
- `lesson_verified(lesson_id PK, verified_at)`
- `notes(id, lesson_id, body, created_at, updated_at)`, `bookmarks(lesson_id PK, created_at)`
- `error_reports(id, lesson_id, body, created_at, resolved_at)`  (fed back into content sessions)
- `quiz_attempts(id, lesson_id, question_id, correct, answered_at)`  (A2)
- `cards(card_id PK, lesson_id, ease, interval_days, repetitions, due_on)`, `card_reviews(...)`  (A2, SM-2)
- `study_log(day, seconds)`, `settings(key PK, value)`  (pace, target, UI state)
- `exercise_progress(exercise_key PK, lesson_id, status done|needed_solution, updated_at)`,
  `exercise_runs(id, exercise_key, lesson_id, passed, total, details JSON, ran_at)`  (migration 3)

A database from before curricula (data/lumen.db, data/search.db) moves into data/ai-ml-engineering/ at
start (paths.move_legacy_data); it never overwrites, and a second copy stays in place with a warning.

## Command line (`./run_lumen.sh --help`)
- No options: the picker. `--curriculum <id>` opens one curriculum directly.
- `--open`, `--action`, `--list-reports` and `--db` use ai-ml-engineering unless `--curriculum` names another.
- `--screenshot x.png` saves the picker, or the curriculum window when one of the options above opens it.
- `--db <file>` (testing): one file = one curriculum, so it opens directly and "Switch curriculum" is off.

## Rules the code must keep
- Offline: the web view may only load local files and inline data; http(s) is blocked (offline.py).
  Online resources (videos, Khan Academy, ...) are shown as links only; the user opens them in their own browser.
- Content is separate from code: the app never edits content files (except via explicit user actions in later phases).
- Private copies and library files are opened for reading only and never exported or uploaded.
- Everything below the UI (content, render, db) is testable without a window.

## Qt environment notes
Keep datasci free of a second Qt: conda's PyQt 6.9 was removed on 2026-09-19 because its qt6.conf
redirected PySide6's plugin paths. If PySide6 ever says "no Qt platform plugin", check the env for a
stray qt.conf/qt6.conf.
