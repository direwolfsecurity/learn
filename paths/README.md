# Paths

A path is an ordered set of steps with a story. Each step points at something that already exists:
a Learn pack, a Practice lab, an event, or a Build tier. A path holds no content of its own beyond its
story and its order. It sits one layer above the packs.

ForgeRange shows a path (menu: **Paths**) to each student or team: where they are, what is done, and what is
recommended next. Nothing on a path is locked. The heavy parts of a Build tier (service checks,
the red cell, save points, ClassCoin production) stay in their own modules; ForgeRange only shows
their results.

Paths are not only for networking. A Web Design or Interactive Media class can write one with no range at all.

| Path | What it is | Status |
|---|---|---|
| [company-ladder](company-ladder/) | Each team builds and defends its own company, tier by tier, all year | Version 1.0 |

## The path file

Each path folder holds a `path.json` and the Markdown pages it names. ForgeRange loads paths from this repo
(Paths > Load paths, by release or branch, or from a zip). Load the Learn packs and Practice labs too, or the
steps show them as "not on this server".

```json
{
  "schema": 1,
  "id": "company-ladder",
  "title": "The company ladder",
  "summary": "One or two sentences for the path's card.",
  "version": "1.0.0",
  "released": "2026-12-11",
  "unit": "team",
  "intro": "README.md",
  "authors": ["Tim Rosenberg"],
  "publisher": "Dire Wolf Security",
  "license": "CC-BY-SA-4.0",
  "changes": [{"version": "1.0.0", "date": "2026-12-11", "notes": "First release."}],
  "steps": [
    {"id": "tier-1", "title": "Tier 1: Online", "phase": "Individual", "doc": "tier-01-online.md",
     "learn": ["ip-addressing"], "labs": ["linux-first-steps"]}
  ],
  "guides": [
    {"id": "service-checks", "title": "Service checks", "doc": "service-checks.md", "audience": "everyone"}
  ]
}
```

- `unit` is `team` (a teacher signs steps off per team) or `student` (per student).
- `learn` lists Learn pack ids from this repo; `labs` lists Practice lab ids from the labs repo.
- A guide's `audience` is `everyone` or `teachers` (teachers only).
- Docs are Markdown in the path's folder. A section headed "Instructor notes" (or "Teacher notes") is
  removed before a student sees the page. Links between docs (`[Tier 2](tier-02-front-door.md)`) work in
  ForgeRange. Plain Markdown only: no HTML.
- Nothing on a path is locked. A step is passed when a teacher signs it off; Learn packs and labs show their
  own progress.
