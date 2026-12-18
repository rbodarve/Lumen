"""HTML for lesson pages, week overviews and resource cards. No Qt here (testable)."""
from __future__ import annotations

import html
from pathlib import Path
from urllib.parse import quote

from lumen import checker, library, paths
from lumen.content import Course, Lesson, Week
from lumen.db import local_date
from lumen.render import markdown_to_html, page


def _q(s) -> str:
    """URL-encode everything (so '+' and '&' in file names survive the round trip)."""
    return quote(str(s), safe="")


e = html.escape
ROLE_NAMES = {"offline_reading": "Reading (offline)", "video_companion": "Video", "further_reading": "Further reading",
              "exercise": "Exercise", "colab_notebook": "Colab notebook", "app_building": "For building the app"}


def res_link(course: Course, rid: str) -> str:
    return f"<a href='lumen:resource?id={_q(rid)}'>{e(course.resources.get(rid, {}).get('title', rid))}</a>"


def open_link(course: Course, rid: str, page=None) -> str:
    """'open' / 'open p. N' tag for a resource with an offline copy (empty if there's nothing to open)."""
    if not library.local_path(course.resources.get(rid, {})):
        return ""
    if page is not None and str(page).isdigit():
        return f" <a class='tag' href='lumen:open?id={_q(rid)}&page={int(page)}'>open p. {int(page)}</a>"
    return f" <a class='tag' href='lumen:open?id={_q(rid)}'>open</a>"


def _source_line(course: Course, rid: str, scope: str = "", page=None) -> str:
    r = course.resources.get(rid, {})
    tags = []
    if not r.get("downloaded"):
        tags.append('<span class="tag online">online</span>')
    who = f" ({e(str(r['author']))})" if r.get("author") else ""
    part = f": {e(scope)}" if scope else ""
    return f"<li>{res_link(course, rid)}{who}{part}{open_link(course, rid, page)}{''.join(tags)}</li>"


def bar_html(done: int, total: int, label: str = "") -> str:
    """A simple progress bar (no scripts)."""
    pct = 100 * done // total if total else 0  # round down, like the picker: 100% only when all are done
    return (f"<div class='bar' title='{done} of {total}'><div class='fill' style='width:{pct}%'></div></div>"
            f"<p class='barlabel'>{e(label) + ': ' if label else ''}{done} of {total} ({pct}%)</p>")


def lesson_status(completed: bool, verified: bool) -> str:
    """The status tail of a lesson's header line; the window swaps it in place when you tick a toolbar button."""
    return "".join(s for s, on in ((" · ✓ completed", completed), (" · ✓ verified against sources", verified)) if on)


def lesson_page(course: Course, lesson: Lesson, completed: bool, verified: bool, ex_state: dict | None = None) -> str:
    meta = f"Week {lesson.week} · lesson {lesson.order}" + (f" · about {lesson.minutes} min" if lesson.minutes else "")
    header = f"<div class='meta'>{meta}<span id='lesson-status'>{lesson_status(completed, verified)}</span>"
    if lesson.objectives:
        header += "<br><b>You will be able to:</b><ul>" + "".join(f"<li>{e(o)}</li>" for o in lesson.objectives) + "</ul>"
    if lesson.sources:
        header += "<b>Sources:</b><ul>" + "".join(_source_line(course, s.get("id", ""), s.get("scope", ""), s.get("page"))
                                                   for s in lesson.sources) + "</ul>"
    header += "</div>"
    return page(markdown_to_html(lesson.body) + exercises_html(lesson, ex_state), title=lesson.title, header_html=header)


def exercise_key(lesson: Lesson, x) -> str:
    return f"{lesson.id}:{x.id}"


def _run_html(run: dict) -> str:
    ok = checker.all_passed(run)
    head = (f"<p class='check {'pass' if ok else 'fail'}'>{'✓' if ok else '✗'} Checks: {run['passed']} of {run['total']} passed"
            f"{' — marked done' if ok else ''}</p>")
    items = "".join(f"<li class='{'pass' if r['ok'] else 'fail'}'>{'✓' if r['ok'] else '✗'} {e(r['name'])}"
                    f"{': ' + e(r['msg']) if r['msg'] else ''}</li>" for r in run.get("results", []))
    body = f"<ul class='checks'>{items}</ul>" if items else ""
    if run.get("error"):
        body += f"<details open><summary>Error</summary><pre>{e(run['error'])}</pre></details>"
    if run.get("output"):
        body += f"<details><summary>What your code printed</summary><pre>{e(run['output'])}</pre></details>"
    return head + body


def exercises_html(lesson: Lesson, state: dict | None = None) -> str:
    """Exercises at the end of a lesson: prompt, hints one by one, hidden solution, status buttons, optional auto-checks.

    state = {"statuses": {key: 'done'|'needed_solution'}, "runs": {key: run dict}, "files": {key: path str or ''}}
    """
    if not lesson.exercises:
        return ""
    state = state or {}
    statuses, runs, files = state.get("statuses", {}), state.get("runs", {}), state.get("files", {})
    total = sum(x.minutes for x in lesson.exercises)
    done = sum(1 for x in lesson.exercises if statuses.get(exercise_key(lesson, x)))
    out = [f"<h2 id='exercises'>Exercises</h2><p class='meta'>Do these in your own Python setup (conda env <code>datasci</code>)"
           f"{f', about {total} min in total' if total else ''}. Try first, then open a hint, and look at the solution last. "
           f"Attempted: {done} of {len(lesson.exercises)}.</p>"]
    for n, x in enumerate(lesson.exercises, 1):
        key = exercise_key(lesson, x)
        base = f"lesson={_q(lesson.id)}&id={_q(x.id)}"
        status = statuses.get(key)
        badge = {"done": "<span class='tag ok'>✓ done</span>",
                 "needed_solution": "<span class='tag warn'>needed the solution</span>"}.get(status, "")
        mins = f" <span class='tag'>~{x.minutes} min</span>" if x.minutes else ""
        auto = " <span class='tag'>auto-checked</span>" if x.auto_checked else ""
        out.append(f"<div class='exercise' id='ex-{e(x.id)}'><h3>{n}. {e(x.title)}{mins}{auto} {badge}</h3>{markdown_to_html(x.prompt)}")
        if x.auto_checked:
            path = files.get(key, "")
            if path:
                out.append(f"<p class='meta'>Your file: <code>{e(path)}</code> · "
                           f"<a href='lumen:exfolder?{base}'>open its folder</a></p>"
                           f"<p><a class='btn primary' href='lumen:excheck?{base}'>▶ Run checks</a></p>")
            else:
                out.append(f"<p><a class='btn' href='lumen:exfile?{base}'>Create my file</a> "
                           "<span class='note'>starter code goes into your work folder; edit it in any editor</span></p>")
            if key in runs:
                out.append(_run_html(runs[key]))
        for i, h in enumerate(x.hints, 1):
            out.append(f"<details class='hint'><summary>Hint {i}</summary>{markdown_to_html(h)}</details>")
        if x.solution:
            out.append(f"<details class='solution'><summary>Show solution</summary>{markdown_to_html(x.solution)}</details>")
        actions = [f"<a class='btn ok' href='lumen:exercise?{base}&status=done'>✓ Done</a>",
                   f"<a class='btn warn' href='lumen:exercise?{base}&status=needed_solution'>Needed the solution</a>"]
        if status:
            actions.append(f"<a class='tag' href='lumen:exercise?{base}&status=clear'>undo</a>")
        out.append(f"<p class='ex-actions'>{' '.join(actions)}</p></div>")
    return "".join(out)


def weak_topics_html(course: Course, weak: dict[str, list[str]], n_wrong: int = 0) -> str:
    """Lessons that look weak (quizzes, flashcards, exercises) + a way to practise the questions you got wrong."""
    weak = {lid: why for lid, why in weak.items() if course.lesson(lid)}
    if not weak and not n_wrong:
        return ""
    out = ["<h2>Weak topics</h2>"]
    if weak:
        out.append("<p class='meta'>Based on your latest quiz answers, flashcard reviews and exercises.</p><ul>")
        out += [f"<li><a href='lumen:lesson?id={_q(lid)}'>{e(course.lesson(lid).title)}</a>: {e('; '.join(why))}</li>"
                for lid, why in sorted(weak.items())]
        out.append("</ul>")
    if n_wrong:
        out.append(f"<p><a class='btn' href='lumen:practice'>Practise my mistakes ({n_wrong} question{'s' if n_wrong != 1 else ''})</a></p>")
    return "".join(out)


def week_page(course: Course, week: Week, completed_ids: set[str], ex_statuses: dict[str, str] | None = None,
              seconds: dict[str, int] | None = None) -> str:
    done = sum(1 for l in week.lessons if l.id in completed_ids)
    parts = [f"<h1>Week {week.number}: {e(week.title)}</h1>"]
    if week.lessons:
        parts.append(bar_html(done, len(week.lessons), "Lessons completed"))
    ex_keys = [exercise_key(l, x) for l in week.lessons for x in l.exercises]
    if ex_keys:
        parts.append(bar_html(sum(1 for k in ex_keys if (ex_statuses or {}).get(k)), len(ex_keys), "Exercises attempted"))
    parts.append(f"<p class='meta'>Core outside material ≈ {week.core_hours:g} h of the "
                 f"{course.budget.get('hours_per_week', 18)} h week</p>")
    if week.topics:
        parts.append("<h2>Topics</h2><ul>" + "".join(f"<li>{e(t)}</li>" for t in week.topics) + "</ul>")
    parts.append("<h2>Lessons</h2>")
    if week.lessons:
        parts.append("<ol>" + "".join(f"<li>{'✓ ' if l.id in completed_ids else ''}<a href='lumen:lesson?id={_q(l.id)}'>"
                                      f"{e(l.title)}</a>{_spent((seconds or {}).get(l.id, 0))}</li>" for l in week.lessons) + "</ol>")
    else:
        parts.append("<p><i>Lessons for this week haven't been written yet.</i></p>")
    parts.append("<h2>Core resources</h2><table><tr><th>Resource</th><th>Part</th><th>Hours</th></tr>")
    for c in week.core:
        tags = ("<span class='tag dated'>dated: concepts only</span>" if c.dated else "") + \
               ("<span class='tag online'>online / pending</span>" if c.online_or_pending else "")
        parts.append(f"<tr><td>{res_link(course, c.id)}{tags}</td><td>{e(c.scope)}</td><td>{c.est_hours:g}</td></tr>")
    parts.append("</table>")
    if week.optional:
        parts.append(f"<h2>Optional ({len(week.optional)})</h2><p class='meta'>Only if you have time.</p><ul>" +
                     "".join(f"<li>{res_link(course, rid)}</li>" for rid in week.optional) + "</ul>")
    return page("".join(parts), title=f"Week {week.number}")


def _hm(minutes: int) -> str:
    return f"{minutes // 60} h {minutes % 60:02d} min" if minutes >= 60 else f"{minutes} min"


def _spent(seconds: int) -> str:
    """' · 25 min' after a lesson in the week list; nothing under a minute."""
    return f" <span class='spent meta'>· {_hm(seconds // 60)}</span>" if seconds >= 60 else ""


def welcome_page(course: Course, completed_ids: set[str], stats: dict | None = None, extra_html: str = "") -> str:
    total = len(course.lessons)
    done = sum(1 for l in course.lessons if l.id in completed_ids)
    body = [f"<h1>{html.escape(course.name or 'Lumen')}</h1><p>{html.escape(course.intro)}</p>",
            bar_html(done, total, "Lessons completed")]
    if stats:
        body.append(
            "<h2>Today</h2><table>"
            f"<tr><td>Studied</td><td>today {_hm(stats['minutes_today'])} · this week {_hm(stats.get('minutes_week', 0))}"
            f" · in total {_hm(stats.get('minutes_total', 0))}</td></tr>"
            f"<tr><td>Streak</td><td>{stats['streak']} day(s) with 10+ minutes</td></tr>"
            + (f"<tr><td>Exercises</td><td>{stats['exercises_attempted']} of {stats['exercises_total']} attempted"
               f" ({stats.get('exercises_needed', 0)} needed the solution)</td></tr>" if stats.get("exercises_total") else "")
            + f"<tr><td>Flashcards due</td><td>{stats['cards_due']}</td></tr>"
            f"<tr><td>Pace</td><td>{e(stats['pace'])} You're in week {int(stats['actual_week'])}; "
            f"the plan puts you in week {int(stats['expected_week'])}.</td></tr>"
            f"<tr><td>Plan</td><td>started {e(stats['start'])}, {stats['total_weeks']} weeks, "
            f"{stats['days_per_week']} study days/week (Study → Set pace…)</td></tr>"
            + (f"<tr><td>Open problem reports</td><td><a href='lumen:reports'>{stats['open_reports']}</a></td></tr>"
               if stats.get("open_reports") else "")
            + "</table>")
    body.append(extra_html)
    body += [
            "<h2>How to use it</h2><ul><li>Pick a week or lesson on the left.</li>"
            "<li>Read the lesson, then work through the week's core resources.</li>"
            "<li>Mark the lesson complete when you're done.</li>"
            "<li>Something looks wrong? Use <b>Report a problem</b>; it's fixed in the next content session.</li></ul>"]
    if course.problems:
        body.append("<h2>Content problems found</h2><ul>" + "".join(f"<li>{e(p)}</li>" for p in course.problems) + "</ul>")
    return page("".join(body), title="Lumen")


# ---------------- A3: library, resources, search, reports ----------------
def resource_page(course: Course, rid: str) -> str:
    r = course.resources.get(rid)
    if not r:
        return page(f"<h1>Unknown resource</h1><p>{e(rid)}</p>")
    rows = [("Type", ROLE_NAMES.get(r.get("role"), r.get("role", ""))), ("Author", r.get("author")), ("Date", r.get("date")),
            ("Length", r.get("length")), ("License", r.get("license")), ("Weeks", ", ".join(map(str, r.get("weeks", [])))),
            ("Level", r.get("level")), ("Cost", r.get("cost"))]
    body = [f"<h1>{e(r.get('title', rid))}</h1>"]
    if r.get("notes"):
        body.append(f"<p>{e(str(r['notes']))}</p>")
    body.append("<table>" + "".join(f"<tr><th>{k}</th><td>{e(str(v))}</td></tr>" for k, v in rows if v) + "</table>")
    lp = library.local_path(r)
    actions = []
    if lp:
        actions.append(f"<a href='lumen:open?id={_q(rid)}'>Open offline copy</a>")
    transcripts = library.transcript_files(r)
    for i in range(len(transcripts)):
        actions.append(f"<a href='lumen:transcript?id={_q(rid)}&n={i}'>Transcript{f' {i + 1}' if len(transcripts) > 1 else ''}</a>")
    if r.get("url"):
        actions.append(f"<a href='{e(r['url'])}'>Open online (in your browser)</a>")
    if r.get("video"):
        actions.append(f"<a href='{e(r['video'])}'>Watch video (in your browser)</a>")
    if r.get("article"):
        actions.append(f"<a href='{e(r['article'])}'>Companion article (in your browser)</a>")
    body.append("<h2>Open</h2><ul>" + "".join(f"<li>{a}</li>" for a in actions) + "</ul>" if actions else
                "<p><i>Nothing to open offline yet.</i></p>")
    if not lp and not r.get("downloaded"):
        body.append("<p class='meta'>This resource is online only (or not downloaded yet). Links open in your web browser.</p>")
    return page("".join(body), title=r.get("title", rid))


def library_page(course: Course) -> str:
    body = ["<h1>Library</h1>",
            f"<p class='meta'>{len(course.resources)} resources · {sum(1 for r in course.resources.values() if r.get('downloaded'))} available offline. "
            "Grouped by the first week they're used in.</p>"]
    by_week: dict[int, list[dict]] = {}
    for r in course.resources.values():
        by_week.setdefault(min(r.get("weeks") or [99]), []).append(r)
    for w in sorted(by_week):
        body.append(f"<h2>{'Week ' + str(w) if w != 99 else 'Other'}</h2><ul>")
        for r in sorted(by_week[w], key=lambda x: (x.get("role", ""), x.get("title", ""))):
            tag = "" if r.get("downloaded") else "<span class='tag online'>online</span>"
            body.append(f"<li>{res_link(course, r['id'])} <span class='tag'>{e(ROLE_NAMES.get(r.get('role'), ''))}</span>{tag}</li>")
        body.append("</ul>")
    return page("".join(body), title="Library")


def folder_page(title: str, folder: Path, rid: str) -> str:
    files = library.folder_files(folder)
    items = "".join(f"<li><a href='lumen:file?id={_q(rid)}&path={_q(str(f.relative_to(paths.ROOT)))}'>"
                    f"{e(str(f.relative_to(folder)))}</a></li>" for f in files)
    return page(f"<h1>{e(title)}</h1><p class='meta'>{len(files)} files</p><ul>{items}</ul>", title=title)


def text_file_page(p: Path, kind: str) -> str:
    raw = p.read_text(encoding="utf-8", errors="replace")
    if kind == "notebook":
        body = markdown_to_html(library.notebook_markdown(p))
    elif kind == "markdown":
        body = markdown_to_html(library.mdx_to_markdown(raw) if p.suffix.lower() == ".mdx" else raw)
    else:
        body = f"<pre>{e(raw)}</pre>"
    return page(f"<p class='meta'>{e(p.name)}</p>{body}", title=p.name)


def transcript_page(course: Course, rid: str, p: Path) -> str:
    r = course.resources.get(rid, {})
    video = r.get("video") or r.get("url", "")
    lines = []
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("["):
            ts, _, text = line.partition("] ")
            lines.append(f"<div><span class='tag'>{e(ts.strip('['))}</span> {e(text)}</div>")
        elif line.strip() and not line.startswith("#"):
            lines.append(f"<div>{e(line)}</div>")
    head = f"<h1>Transcript: {e(r.get('title', rid))}</h1><p class='meta'>{e(p.name)} · private working copy · " \
           f"<a href='{e(video)}'>watch online</a></p>"
    return page(head + "".join(lines), title="Transcript")


def _file_rel(course: Course, rid: str, file_in_folder: str) -> str:
    """Path (relative to the project) of a file inside a folder resource, for FILE search hits."""
    r = course.resources.get(rid, {})
    base = paths.ROOT / r.get("local_file", "")
    if base.name == "index.html":
        base = base.parent
    return str((base / file_in_folder).relative_to(paths.ROOT)) if base.is_dir() else r.get("local_file", "")


def search_page(course: Course, query: str, results: list[dict], notes: list) -> str:
    def snip(s: str) -> str:
        return e(s).replace("\x02", "<mark>").replace("\x03", "</mark>")
    body = [f"<h1>Search: {e(query)}</h1>"]
    if notes:
        body.append("<h2>Your notes</h2><ul>" + "".join(
            f"<li><a href='lumen:lesson?id={_q(n['lesson_id'])}'>{e(course.lesson_title(n['lesson_id']))}</a>: "
            f"{e(n['body'][:160])}</li>" for n in notes) + "</ul>")
    groups = {"lesson": "Lessons", "exercise": "Exercises", "card": "Flashcards", "question": "Quiz questions", "source": "Library (full text)"}
    for kind, label in groups.items():
        hits = [r for r in results if r["kind"] == kind]
        if not hits:
            continue
        body.append(f"<h2>{label} ({len(hits)})</h2><ul>")
        for h in hits:
            if kind == "source":
                loc = h["loc"]
                target = f"lumen:open?id={_q(h['ref'])}"
                if loc.startswith("PAGE "):
                    target += f"&page={loc.split()[1]}"
                elif loc.startswith("FILE "):
                    target = f"lumen:file?id={_q(h['ref'])}&path={_q(_file_rel(course, h['ref'], loc[5:]))}"
                link = f"<a href='{target}'>{e(h['title'])}</a> <span class='tag'>{e(loc.title() if loc.startswith('PAGE') else loc[5:])}</span>" \
                       f" <a class='tag' href='lumen:resource?id={_q(h['ref'])}'>details</a>"
            else:
                link = f"<a href='lumen:lesson?id={_q(h['ref'])}'>{e(h['title'])}</a>"
            body.append(f"<li>{link}<div class='snippet'>{snip(h['snippet'])}</div></li>")
        body.append("</ul>")
    if len(body) == 1:
        body.append("<p>No matches. Try fewer or different words; use \"quotes\" for exact phrases.</p>")
    return page("".join(body), title="Search")


def reports_page(course: Course, reports: list) -> str:
    body = ["<h1>Problem reports</h1><p class='meta'>Things you flagged as wrong or confusing. They're reviewed in the next "
            "content session; mark one resolved once it's fixed.</p>"]
    if not reports:
        body.append("<p>No open reports.</p>")
    for r in reports:
        title = course.lesson_title(r["lesson_id"])
        body.append(f"<div class='meta' style='margin:.8em 0'><b><a href='lumen:lesson?id={_q(r['lesson_id'])}'>{e(title)}</a></b>"
                    f" · {e(local_date(r['created_at']))}<br>{e(r['body'])}<br><a href='lumen:resolve?id={r['id']}'>Mark resolved</a></div>")
    return page("".join(body), title="Problem reports")


def bookmarks_html(course: Course, ids: list[str]) -> str:
    if not ids:
        return ""
    return "<h2>Bookmarks</h2><ul>" + "".join(
        f"<li><a href='lumen:lesson?id={_q(i)}'>{e(course.lesson_title(i))}</a></li>" for i in ids) + "</ul>"
