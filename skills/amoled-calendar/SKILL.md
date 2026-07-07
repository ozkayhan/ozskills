---
name: amoled-calendar
description: "Turn pasted Turkish daily or weekly plan text into a polished AMOLED calendar HTML file. Use this skill whenever the user pastes a schedule with lines like 08:00 - 09:30, day headings, tasks, locations in @ [place], or asks to make/open a calendar, weekly plan, program table, timeline, takvim, ajanda, or HDMS-style page from free-form plan text. The skill parses the text into structured events, assigns deterministic category colors, renders the bundled calendar UI, and opens it locally."
allowed-tools: "Read Write Bash(python3 *) Bash(open *)"
compatibility: "Requires Python 3.8+; macOS open is used only to launch the generated HTML when available."
---

# amoled-calendar

Convert a pasted plan into a local, deterministic AMOLED calendar page.

Use the bundled script instead of hand-writing the HTML. The script owns the parsing, category mapping, layout, stats, and browser-opening behavior so future runs stay consistent while the schedule data can change completely.

## Input Shape

Accept free-form Turkish plan text. Ignore wrapper text before and after the actual schedule.

Recognize day headings such as:

```markdown
### Salı (7 Temmuz 2026) - Bugün
### Çarşamba (8 Temmuz 2026)
```

Recognize event lines such as:

```markdown
* `08:20 - 10:00` | 💻 **Mülakat Hazırlığı** - online mülakat öncesi son hazırlıklar @ [Ev]
* `12:20 - 12:40` | 🚗 **Yol / Ulaşım** - evden Aile Sağlığı Merkezi'ne yürüyüş
```

Interpret the rightmost `@ [Yer]` as location. If it is missing, leave location empty. Treat the bold text as the event title/category label, and the text after ` - ` as the description.

## Workflow

1. Save the user's pasted plan text to a temporary input file, preferably under `.context/amoled-calendar/`.
2. Run:

```bash
python3 skills/amoled-calendar/scripts/render_schedule.py <input-file>
```

3. Let the script print the output path and open the generated HTML automatically.
4. If the user only wants the file and not opening, pass `--no-open`.

## Output Rules

The output is a single standalone `.html` file. Do not create a framework app for this task.

The generated page should:

- Preserve every parsed event exactly enough to be useful: day, start, end, title, description, and location.
- Support any number of days and events. One event, one day, a full week, or a dense multi-day plan should all render.
- Leave gaps empty when the input has free time.
- Refuse only when no valid event lines can be parsed; otherwise render what was found and report warnings.
- Use deterministic category assignment. Known categories map to fixed semantic buckets; unknown categories get stable colors from their label hash.
- Keep the visual system fixed: AMOLED black background, left sidebar, search, category filters, weekly stats, time grid, hover details, current-time indicator.

## Categorization

Use these semantic buckets when the title or description clearly matches:

| Bucket | Common matches |
|---|---|
| `sleep` | Uyku |
| `routine` | Sabah Rutini, Akşam Rutini, rutin |
| `transport` | Yol, Ulaşım, yürüyüş, taksi, metro, otobüs |
| `sport` | Spor, GYM, antrenman, kardiyo |
| `hygiene` | Duş, bakım, berber, toparlanma |
| `work` | Deep Work, çalışma, iş, mülakat, ders seçimi, Codex |
| `errands` | Ev İşleri, kişisel işler, çamaşır, temizlik, doktor |
| `break` | Mola, dinlenme |
| `meal` | kahvaltı, yemek |
| `leisure` | sosyal, serbest zaman |

If none match, let the script create a stable custom category from the title. Do not invent new semantics by guessing too hard; predictable colors matter more than clever classification.

## Example

```bash
mkdir -p .context/amoled-calendar
pbpaste > .context/amoled-calendar/input.md
python3 skills/amoled-calendar/scripts/render_schedule.py .context/amoled-calendar/input.md
```

For validation during development:

```bash
python3 skills/amoled-calendar/scripts/render_schedule.py .context/amoled-calendar/input.md --no-open --output .context/amoled-calendar/preview.html
```
