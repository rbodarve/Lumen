"""HTML for lesson pages, week overviews and resource cards. No Qt here (testable)."""
from __future__ import annotations

import html

from lumen.content import Course, Lesson, Week
from lumen.render import markdown_to_html, page

e = html.escape


def resource_label(course: Course, rid: str) -> str:
    r = course.resources.get(rid, {})
    return r.get("title", rid)


def _source_line(course: Course, rid: str, scope: str = "") -> str:
    r = course.resources.get(rid, {})
    tags = []
    if not r.get("downloaded"):
        tags.append('<span class="tag online">online</span>')
    who = f" ({e(str(r['author']))})" if r.get("author") else ""
    part = f": {e(scope)}" if scope else ""
    return f"<li>{e(r.get('title', rid))}{who}{part}{''.join(tags)}</li>"


def lesson_page(course: Course, lesson: Lesson, completed: bool, verified: bool) -> str:
    meta = [f"Week {lesson.week} · lesson {lesson.order}" + (f" · about {lesson.minutes} min" if lesson.minutes else "")]
    if completed:
        meta.append("✓ completed")
    if verified:
        meta.append("✓ verified against sources")
    header = f"<div class='meta'>{' · '.join(meta)}"
    if lesson.objectives:
        header += "<br><b>You will be able to:</b><ul>" + "".join(f"<li>{e(o)}</li>" for o in lesson.objectives) + "</ul>"
    if lesson.sources:
        header += "<b>Sources:</b><ul>" + "".join(_source_line(course, s.get("id", ""), s.get("scope", "")) for s in lesson.sources) + "</ul>"
    header += "</div>"
    return page(markdown_to_html(lesson.body), title=lesson.title, header_html=header)


def week_page(course: Course, week: Week, completed_ids: set[str]) -> str:
    done = sum(1 for l in week.lessons if l.id in completed_ids)
    parts = [f"<h1>Week {week.number}: {e(week.title)}</h1>"]
    parts.append(f"<p class='meta'>Lessons completed: {done} of {len(week.lessons)} · "
                 f"core outside material ≈ {week.core_hours:g} h of the {course.budget.get('hours_per_week', 18)} h week</p>")
    if week.topics:
        parts.append("<h2>Topics</h2><ul>" + "".join(f"<li>{e(t)}</li>" for t in week.topics) + "</ul>")
    parts.append("<h2>Lessons</h2>")
    if week.lessons:
        parts.append("<ol>" + "".join(f"<li>{'✓ ' if l.id in completed_ids else ''}{e(l.title)}</li>" for l in week.lessons) + "</ol>")
    else:
        parts.append("<p><i>Lessons for this week haven't been written yet.</i></p>")
    parts.append("<h2>Core resources</h2><table><tr><th>Resource</th><th>Part</th><th>Hours</th></tr>")
    for c in week.core:
        tags = ("<span class='tag dated'>dated: concepts only</span>" if c.dated else "") + \
               ("<span class='tag online'>online / pending</span>" if c.online_or_pending else "")
        parts.append(f"<tr><td>{e(resource_label(course, c.id))}{tags}</td><td>{e(c.scope)}</td><td>{c.est_hours:g}</td></tr>")
    parts.append("</table>")
    if week.optional:
        parts.append(f"<h2>Optional ({len(week.optional)})</h2><p class='meta'>Only if you have time.</p><ul>" +
                     "".join(f"<li>{e(resource_label(course, rid))}</li>" for rid in week.optional) + "</ul>")
    return page("".join(parts), title=f"Week {week.number}")


def welcome_page(course: Course, completed_ids: set[str], stats: dict | None = None) -> str:
    total = len(course.lessons)
    done = sum(1 for l in course.lessons if l.id in completed_ids)
    body = ["<h1>Lumen</h1><p>Your offline AI engineering course: 12 weeks plus a buffer week.</p>",
            f"<p class='meta'>Lessons completed: {done} of {total}</p>"]
    if stats:
        body.append(
            "<h2>Today</h2><table>"
            f"<tr><td>Studied today</td><td>{stats['minutes_today']} min</td></tr>"
            f"<tr><td>Streak</td><td>{stats['streak']} day(s) with 10+ minutes</td></tr>"
            f"<tr><td>Flashcards due</td><td>{stats['cards_due']}</td></tr>"
            f"<tr><td>Pace</td><td>{e(stats['pace'])} You're in week {int(stats['actual_week'])}; "
            f"the plan puts you in week {int(stats['expected_week'])}.</td></tr>"
            f"<tr><td>Plan</td><td>started {e(stats['start'])}, {stats['total_weeks']} weeks, "
            f"{stats['days_per_week']} study days/week (Study → Set pace…)</td></tr>"
            + (f"<tr><td>Open problem reports</td><td>{stats['open_reports']}</td></tr>" if stats.get("open_reports") else "")
            + "</table>")
    body += [
            "<h2>How to use it</h2><ul><li>Pick a week or lesson on the left.</li>"
            "<li>Read the lesson, then work through the week's core resources.</li>"
            "<li>Mark the lesson complete when you're done.</li>"
            "<li>Something looks wrong? Use <b>Report a problem</b>; it's fixed in the next content session.</li></ul>"]
    if course.problems:
        body.append("<h2>Content problems found</h2><ul>" + "".join(f"<li>{e(p)}</li>" for p in course.problems) + "</ul>")
    return page("".join(body), title="Lumen")
