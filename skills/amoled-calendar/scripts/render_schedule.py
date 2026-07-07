#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
import sys
import unicodedata
import webbrowser
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple


DAY_NAMES = {
    "pazartesi": ("Pzt", 0),
    "salı": ("Sal", 1),
    "sali": ("Sal", 1),
    "çarşamba": ("Çar", 2),
    "carsamba": ("Çar", 2),
    "perşembe": ("Per", 3),
    "persembe": ("Per", 3),
    "cuma": ("Cum", 4),
    "cumartesi": ("Cmt", 5),
    "pazar": ("Paz", 6),
}

MONTHS = {
    "ocak": 1,
    "şubat": 2,
    "subat": 2,
    "mart": 3,
    "nisan": 4,
    "mayıs": 5,
    "mayis": 5,
    "haziran": 6,
    "temmuz": 7,
    "ağustos": 8,
    "agustos": 8,
    "eylül": 9,
    "eylul": 9,
    "ekim": 10,
    "kasım": 11,
    "kasim": 11,
    "aralık": 12,
    "aralik": 12,
}

BASE_CATEGORIES = {
    "sleep": {
        "label": "😴 Uyku",
        "match": ["uyku", "sleep"],
        "hue": 245,
        "sat": 70,
    },
    "routine": {
        "label": "☀️ Rutinler",
        "match": ["rutin", "sabah", "akşam rutini", "aksam rutini"],
        "hue": 38,
        "sat": 80,
    },
    "transport": {
        "label": "🚗 Ulaşım",
        "match": ["yol", "ulaşım", "ulasim", "yürüyüş", "yuruyus", "taksi", "metro", "otobüs", "otobus", "geçiş", "gecis", "dönüş", "donus"],
        "hue": 180,
        "sat": 75,
    },
    "sport": {
        "label": "🏋️ Spor",
        "match": ["spor", "gym", "antrenman", "kardiyo", "fitness"],
        "hue": 0,
        "sat": 78,
    },
    "hygiene": {
        "label": "🚿 Bakım & Hijyen",
        "match": ["duş", "dus", "bakım", "bakim", "berber", "tıraş", "tiras", "toparlanma", "kıl", "kil"],
        "hue": 195,
        "sat": 75,
    },
    "work": {
        "label": "💻 Çalışma & İş",
        "match": ["deep work", "çalışma", "calisma", "bireysel çalışma", "bireysel calisma", "iş görüşmesi", "is gorusmesi", "mülakat", "mulakat", "codex", "ders seçimi", "ders secimi", "stabilizasyon", "launch", "docs", "ux", "backend", "product hunt"],
        "hue": 220,
        "sat": 75,
    },
    "errands": {
        "label": "🧺 Ev & İşler",
        "match": ["ev işleri", "ev isleri", "kişisel işler", "kisisel isler", "çamaşır", "camasir", "temizlik", "doktor", "muayene", "kurs", "takı", "taki", "çöp", "cop", "supplement"],
        "hue": 280,
        "sat": 65,
    },
    "break": {
        "label": "☕ Mola",
        "match": ["mola", "dinlenme", "kahve"],
        "hue": 60,
        "sat": 35,
    },
    "meal": {
        "label": "🍳 Yemek",
        "match": ["yemek", "kahvaltı", "kahvalti", "öğle", "ogle", "akşam yemeği", "aksam yemegi"],
        "hue": 142,
        "sat": 65,
    },
    "leisure": {
        "label": "🔓 Sosyal & Serbest",
        "match": ["sosyal", "serbest", "buluşma", "bulusma", "arkadaş", "arkadas", "dinlenme / serbest"],
        "hue": 330,
        "sat": 70,
    },
}

CATEGORY_PRIORITY = [
    "sleep",
    "routine",
    "transport",
    "sport",
    "hygiene",
    "errands",
    "break",
    "meal",
    "leisure",
    "work",
]


@dataclass
class Day:
    raw_name: str
    label: str
    short: str
    date_text: str
    date_iso: Optional[str]
    day_order: int


@dataclass
class Event:
    day_index: int
    start: str
    end: str
    title: str
    desc: str
    loc: str
    category: str
    category_label: str


def normalize_text(value: str) -> str:
    value = value.casefold().strip()
    value = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in value if not unicodedata.combining(ch))


def slugify(value: str) -> str:
    norm = normalize_text(value)
    norm = re.sub(r"[^a-z0-9]+", "-", norm)
    norm = re.sub(r"-{2,}", "-", norm).strip("-")
    return norm[:48] or "other"


def strip_markdown(value: str) -> str:
    value = re.sub(r"`([^`]*)`", r"\1", value)
    value = re.sub(r"\*\*([^*]+)\*\*", r"\1", value)
    value = re.sub(r"\*([^*]+)\*", r"\1", value)
    return value.strip()


def parse_date(day_name: str, paren_text: str) -> Tuple[str, Optional[str]]:
    if not paren_text:
        return "", None
    cleaned = strip_markdown(paren_text)
    match = re.search(r"(\d{1,2})\s+([A-Za-zÇĞİÖŞÜçğıöşü]+)\s+(\d{4})", cleaned)
    if not match:
        return cleaned, None
    day = int(match.group(1))
    month_name = normalize_text(match.group(2))
    year = int(match.group(3))
    month = MONTHS.get(month_name)
    if not month:
        return cleaned, None
    return cleaned, f"{year:04d}-{month:02d}-{day:02d}"


def parse_heading(line: str) -> Optional[Tuple[str, str]]:
    clean = line.strip()
    clean = re.sub(r"^#{1,6}\s*", "", clean)
    match = re.match(r"([A-Za-zÇĞİÖŞÜçğıöşü]+)(?:\s*\(([^)]*)\))?", clean)
    if not match:
        return None
    name = match.group(1).strip()
    if normalize_text(name) not in DAY_NAMES:
        return None
    return name, (match.group(2) or "").strip()


def parse_event_line(line: str) -> Optional[Tuple[str, str, str]]:
    pattern = re.compile(
        r"(?:^|\s)[*-]?\s*`?(\d{1,2}:\d{2})\s*[-–—]\s*(\d{1,2}:\d{2}|24:00)`?\s*(?:\||:|-)\s*(.+)$"
    )
    match = pattern.search(line.strip())
    if not match:
        return None
    return match.group(1), match.group(2), match.group(3).strip()


def split_body(body: str) -> Tuple[str, str, str]:
    body = strip_markdown(body)
    loc = ""
    loc_match = re.search(r"\s@\s*\[([^\]]+)\]\s*$", body)
    if loc_match:
        loc = loc_match.group(1).strip()
        body = body[: loc_match.start()].strip()

    title = body
    desc = ""
    if " - " in body:
        title, desc = body.split(" - ", 1)
    elif " – " in body:
        title, desc = body.split(" – ", 1)
    elif " — " in body:
        title, desc = body.split(" — ", 1)
    title = title.strip()
    desc = desc.strip()
    return title, desc, loc


def categorize(title: str, desc: str) -> Tuple[str, str]:
    # Title carries the user's intended label. Prefer it over incidental words in
    # descriptions, e.g. "Serbest Zaman - dinlenme" should stay leisure.
    title_searchable = normalize_text(title)
    desc_searchable = normalize_text(desc)
    for searchable in (title_searchable, f"{title_searchable} {desc_searchable}"):
        for key in CATEGORY_PRIORITY:
            meta = BASE_CATEGORIES[key]
            for token in meta["match"]:
                if normalize_text(token) in searchable:
                    return key, str(meta["label"])
    for key in CATEGORY_PRIORITY:
        meta = BASE_CATEGORIES[key]
        for token in meta["match"]:
            if normalize_text(token) in desc_searchable:
                return key, str(meta["label"])
    label = re.sub(r"^[^\wÇĞİÖŞÜçğıöşü]+", "", title).strip() or "Diğer"
    return f"custom-{slugify(label)}", label


def time_to_minutes(value: str) -> int:
    hour, minute = [int(part) for part in value.split(":", 1)]
    return hour * 60 + minute


def validate_time(start: str, end: str) -> bool:
    return 0 <= time_to_minutes(start) < time_to_minutes(end) <= 24 * 60


def parse_schedule(text: str) -> Tuple[List[Day], List[Event], List[str]]:
    days: List[Day] = []
    events: List[Event] = []
    warnings: List[str] = []
    current_day: Optional[int] = None

    for line_number, line in enumerate(text.splitlines(), start=1):
        heading = parse_heading(line)
        if heading:
            name, paren = heading
            norm = normalize_text(name)
            short, order = DAY_NAMES[norm]
            date_text, date_iso = parse_date(name, paren)
            current_day = len(days)
            days.append(
                Day(
                    raw_name=name,
                    label=name.capitalize(),
                    short=short,
                    date_text=date_text,
                    date_iso=date_iso,
                    day_order=order,
                )
            )
            continue

        parsed = parse_event_line(line)
        if not parsed:
            continue
        if current_day is None:
            warnings.append(f"Line {line_number}: event ignored because it appears before any day heading.")
            continue

        start, end, body = parsed
        if not validate_time(start, end):
            warnings.append(f"Line {line_number}: invalid time range {start} - {end}; ignored.")
            continue

        title, desc, loc = split_body(body)
        category, category_label = categorize(title, desc)
        events.append(
            Event(
                day_index=current_day,
                start=start,
                end=end,
                title=title,
                desc=desc,
                loc=loc,
                category=category,
                category_label=category_label,
            )
        )

    return days, events, warnings


def category_color(category: str, category_label: str) -> Dict[str, str]:
    if category in BASE_CATEGORIES:
        meta = BASE_CATEGORIES[category]
        hue = int(meta["hue"])
        sat = int(meta["sat"])
    else:
        seed = sum((idx + 1) * ord(ch) for idx, ch in enumerate(category_label))
        hue = seed % 360
        sat = 58 + (seed % 20)
    return {
        "bg": f"hsla({hue}, {sat}%, 15%, 0.46)",
        "border": f"hsl({hue}, {min(sat + 8, 92)}%, 56%)",
        "text": f"hsl({hue}, {min(sat + 10, 96)}%, 84%)",
    }


def build_categories(events: Iterable[Event]) -> Dict[str, Dict[str, str]]:
    categories: Dict[str, Dict[str, str]] = {}
    for event in events:
        if event.category not in categories:
            colors = category_color(event.category, event.category_label)
            categories[event.category] = {"label": event.category_label, **colors}
    return categories


def week_label(days: List[Day]) -> str:
    dated = [day for day in days if day.date_text]
    if not dated:
        return "Plan Görünümü"
    if len(dated) == 1:
        return dated[0].date_text
    return f"{dated[0].date_text} - {dated[-1].date_text}"


def event_to_dict(event: Event) -> Dict[str, object]:
    return {
        "day": event.day_index,
        "start": event.start,
        "end": event.end,
        "title": event.title,
        "desc": event.desc,
        "loc": event.loc,
        "category": event.category,
    }


def day_to_dict(day: Day, index: int) -> Dict[str, object]:
    return {
        "index": index,
        "name": day.label,
        "short": day.short,
        "dateText": day.date_text,
        "dateIso": day.date_iso,
        "dayOrder": day.day_order,
        "number": day.date_text.split(" ", 1)[0] if day.date_text else str(index + 1),
    }


def json_for_script(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def render_html(days: List[Day], events: List[Event], warnings: List[str]) -> str:
    categories = build_categories(events)
    generated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    stats = {
        "eventCount": len(events),
        "dayCount": len(days),
        "totalMinutes": sum(time_to_minutes(event.end) - time_to_minutes(event.start) for event in events),
    }
    payload = {
        "days": [day_to_dict(day, idx) for idx, day in enumerate(days)],
        "events": [event_to_dict(event) for event in events],
        "categories": categories,
        "weekLabel": week_label(days),
        "generatedAt": generated_at,
        "warnings": warnings,
        "stats": stats,
    }
    payload_json = json_for_script(payload)
    escaped_title = html.escape(f"AMOLED Takvim - {week_label(days)}")

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escaped_title}</title>
  <meta name="description" content="AMOLED siyah temalı, otomatik üretilmiş haftalık plan takvimi.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg-amoled: #000000;
      --surface-panel: rgba(5, 5, 5, 0.86);
      --surface-card: rgba(18, 18, 18, 0.72);
      --surface-card-hover: rgba(28, 28, 28, 0.92);
      --border-color: rgba(255, 255, 255, 0.08);
      --border-color-subtle: rgba(255, 255, 255, 0.045);
      --text-primary: #ffffff;
      --text-secondary: #94a3b8;
      --text-muted: #64748b;
      --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      --font-heading: 'Outfit', var(--font-sans);
      --hour-height: 80px;
      --min-scale: 1.333333px;
      --day-count: {max(len(days), 1)};
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      min-height: 100vh;
      background: var(--bg-amoled);
      color: var(--text-primary);
      font-family: var(--font-sans);
      overflow: hidden;
    }}
    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: transparent; }}
    ::-webkit-scrollbar-thumb {{ background: rgba(255, 255, 255, 0.16); border-radius: 4px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: rgba(255, 255, 255, 0.3); }}
    .app-container {{ display: flex; width: 100vw; height: 100vh; }}
    .sidebar {{
      width: 320px;
      flex: 0 0 320px;
      border-right: 1px solid var(--border-color);
      background: var(--surface-panel);
      backdrop-filter: blur(20px);
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 26px;
      z-index: 20;
    }}
    .brand-section {{ display: flex; align-items: center; gap: 12px; }}
    .logo-glow {{
      width: 12px;
      height: 12px;
      background: #60a5fa;
      border-radius: 50%;
      box-shadow: 0 0 14px #60a5fa;
    }}
    .brand-title {{
      font-family: var(--font-heading);
      font-size: 20px;
      font-weight: 700;
      letter-spacing: 0;
    }}
    .week-label {{
      font-family: var(--font-heading);
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
    }}
    .week-sublabel {{ margin-top: 6px; font-size: 12px; color: var(--text-secondary); line-height: 1.45; }}
    .search-box {{ position: relative; }}
    .search-box input {{
      width: 100%;
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid var(--border-color);
      border-radius: 8px;
      padding: 10px 14px 10px 36px;
      color: var(--text-primary);
      font-size: 13px;
      outline: none;
    }}
    .search-box input:focus {{
      border-color: rgba(255, 255, 255, 0.26);
      background: rgba(255, 255, 255, 0.08);
    }}
    .search-box::before {{
      content: "⌕";
      position: absolute;
      left: 13px;
      top: 50%;
      transform: translateY(-52%);
      color: var(--text-muted);
      font-size: 18px;
    }}
    .section-title {{
      font-family: var(--font-heading);
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 1px;
      color: var(--text-muted);
      margin-bottom: 12px;
    }}
    .filters-list {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      max-height: 260px;
      overflow-y: auto;
      padding-right: 4px;
    }}
    .filter-item {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 8px 12px;
      border-radius: 6px;
      cursor: pointer;
      font-size: 12px;
      font-weight: 500;
      color: var(--text-secondary);
      border: 1px solid transparent;
      transition: background 0.15s ease, color 0.15s ease, border-color 0.15s ease;
    }}
    .filter-item:hover, .filter-item.active {{
      background: rgba(255, 255, 255, 0.06);
      color: var(--text-primary);
      border-color: rgba(255, 255, 255, 0.1);
    }}
    .filter-label-group {{ min-width: 0; display: flex; align-items: center; gap: 8px; }}
    .filter-label-group span:last-child {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .filter-color {{ width: 10px; height: 10px; border-radius: 50%; flex: 0 0 10px; }}
    .filter-count {{
      font-size: 10px;
      color: var(--text-muted);
      background: rgba(255, 255, 255, 0.05);
      padding: 2px 6px;
      border-radius: 10px;
    }}
    .stats-container {{
      display: flex;
      flex-direction: column;
      gap: 12px;
      background: rgba(255, 255, 255, 0.012);
      border: 1px solid var(--border-color-subtle);
      border-radius: 8px;
      padding: 16px;
    }}
    .stat-row {{ display: flex; flex-direction: column; gap: 6px; }}
    .stat-meta {{ display: flex; justify-content: space-between; gap: 10px; font-size: 12px; }}
    .stat-label {{ color: var(--text-secondary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .stat-value {{ font-weight: 600; white-space: nowrap; }}
    .stat-bar-outer {{ height: 6px; background: rgba(255, 255, 255, 0.05); border-radius: 3px; overflow: hidden; }}
    .stat-bar-inner {{ height: 100%; border-radius: 3px; width: 0; }}
    .calendar-container {{ flex: 1 1 auto; min-width: 0; height: 100vh; display: flex; flex-direction: column; background: #000; }}
    .calendar-header-row {{
      display: grid;
      grid-template-columns: 70px repeat(var(--day-count), minmax(180px, 1fr));
      min-width: calc(70px + var(--day-count) * 180px);
      border-bottom: 1px solid var(--border-color);
      background: rgba(0, 0, 0, 0.86);
      backdrop-filter: blur(12px);
      z-index: 9;
      flex-shrink: 0;
    }}
    .header-scroll {{ overflow-x: auto; overflow-y: hidden; flex-shrink: 0; }}
    .header-cell {{
      min-width: 0;
      padding: 15px 8px;
      text-align: center;
      border-right: 1px solid var(--border-color-subtle);
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 6px;
    }}
    .header-cell:first-child {{ border-right: 1px solid var(--border-color); position: sticky; left: 0; background: #000; z-index: 3; }}
    .day-name {{
      font-family: var(--font-heading);
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--text-muted);
    }}
    .day-number-wrapper {{
      min-width: 32px;
      height: 32px;
      padding: 0 9px;
      display: flex;
      align-items: center;
      justify-content: center;
      border-radius: 999px;
      font-family: var(--font-heading);
      font-weight: 600;
      font-size: 15px;
      color: var(--text-secondary);
    }}
    .header-cell.today .day-number-wrapper {{
      background: #fff;
      color: #000;
      box-shadow: 0 0 12px rgba(255, 255, 255, 0.22);
    }}
    .header-cell.today .day-name {{ color: #fff; }}
    .calendar-grid-scroll {{ flex: 1 1 auto; overflow: auto; position: relative; }}
    .calendar-grid-body {{
      display: grid;
      grid-template-columns: 70px repeat(var(--day-count), minmax(180px, 1fr));
      min-width: calc(70px + var(--day-count) * 180px);
      position: relative;
      height: calc(24 * var(--hour-height));
    }}
    .time-label-column {{
      border-right: 1px solid var(--border-color);
      background: rgba(0, 0, 0, 0.84);
      position: sticky;
      left: 0;
      z-index: 5;
    }}
    .hour-label {{ height: var(--hour-height); position: relative; font-size: 11px; color: var(--text-muted); text-align: right; padding-right: 10px; }}
    .hour-label span {{ position: absolute; top: -6px; right: 10px; background: #000; padding: 0 4px; }}
    .grid-lines-layer {{
      position: absolute;
      top: 0;
      left: 70px;
      right: 0;
      bottom: 0;
      pointer-events: none;
      display: flex;
      flex-direction: column;
    }}
    .grid-hour-row {{ height: var(--hour-height); border-bottom: 1px solid var(--border-color-subtle); width: 100%; }}
    .grid-columns-layer {{
      grid-column: 2 / span var(--day-count);
      display: grid;
      grid-template-columns: repeat(var(--day-count), minmax(180px, 1fr));
      height: 100%;
      position: relative;
    }}
    .day-column-events {{ position: relative; height: 100%; border-right: 1px solid var(--border-color-subtle); }}
    .day-column-events.today-column {{ background: rgba(255, 255, 255, 0.017); }}
    .event-card {{
      position: absolute;
      left: 4px;
      right: 4px;
      border-left: 3px solid;
      border-radius: 6px;
      padding: 8px 10px;
      font-size: 11px;
      line-height: 1.3;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      gap: 3px;
      cursor: pointer;
      backdrop-filter: blur(4px);
      transition: transform 0.2s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.2s ease, filter 0.2s ease;
    }}
    .event-card:hover {{
      transform: translateY(-2px) scale(1.02);
      box-shadow: 0 10px 25px rgba(0, 0, 0, 0.8), 0 0 1px rgba(255, 255, 255, 0.2);
      z-index: 8 !important;
      filter: saturate(1.16) brightness(1.08);
    }}
    .event-card-title {{
      font-weight: 600;
      font-family: var(--font-heading);
      white-space: nowrap;
      text-overflow: ellipsis;
      overflow: hidden;
    }}
    .event-card-time {{ font-size: 9.5px; opacity: 0.8; white-space: nowrap; }}
    .event-card-desc {{
      font-size: 9.5px;
      opacity: 0.72;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
      margin-top: 1px;
    }}
    .event-card-location {{
      margin-top: auto;
      font-size: 9px;
      font-weight: 500;
      display: flex;
      align-items: center;
      gap: 3px;
      opacity: 0.92;
    }}
    .event-card.short-event {{ padding: 2px 8px; justify-content: center; }}
    .event-card.short-event .event-card-desc, .event-card.short-event .event-card-location {{ display: none; }}
    .event-card.short-event .event-card-title {{ font-size: 9.5px; }}
    .event-card.short-event .event-card-time {{ font-size: 8.5px; margin-left: 4px; }}
    .event-card-short-content {{ display: flex; align-items: center; min-width: 0; }}
    .event-card.dimmed {{ opacity: 0.15 !important; filter: grayscale(0.5); pointer-events: none; }}
    .event-card.highlighted {{ box-shadow: 0 0 15px currentColor; transform: scale(1.01); z-index: 7; }}
    .current-time-line {{
      position: absolute;
      left: 70px;
      right: 0;
      height: 2px;
      background: #ef4444;
      z-index: 10;
      pointer-events: none;
      box-shadow: 0 0 8px #ef4444;
      display: none;
    }}
    .current-time-circle {{
      position: absolute;
      left: -5px;
      top: -4px;
      width: 10px;
      height: 10px;
      background: #ef4444;
      border-radius: 50%;
      box-shadow: 0 0 8px #ef4444;
    }}
    .event-popover {{
      position: fixed;
      width: min(290px, calc(100vw - 24px));
      background: rgba(12, 12, 12, 0.96);
      border: 1px solid var(--border-color);
      border-radius: 8px;
      padding: 16px;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.8), 0 0 0 1px rgba(255, 255, 255, 0.05);
      z-index: 999;
      pointer-events: none;
      display: none;
      opacity: 0;
      transform: scale(0.96) translateY(5px);
      transition: opacity 0.2s cubic-bezier(0.16, 1, 0.3, 1), transform 0.2s cubic-bezier(0.16, 1, 0.3, 1);
      backdrop-filter: blur(20px);
    }}
    .event-popover.show {{ display: block; opacity: 1; transform: scale(1) translateY(0); }}
    .popover-header {{ display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }}
    .popover-badge {{ font-size: 9px; font-weight: 700; text-transform: uppercase; padding: 2px 8px; border-radius: 20px; letter-spacing: 0.5px; }}
    .popover-title {{ font-family: var(--font-heading); font-size: 15px; font-weight: 600; margin-bottom: 6px; color: var(--text-primary); line-height: 1.3; }}
    .popover-time {{ font-size: 12px; color: var(--text-secondary); margin-bottom: 12px; }}
    .popover-divider {{ height: 1px; background: var(--border-color); margin-bottom: 12px; }}
    .popover-body {{ font-size: 12px; color: var(--text-secondary); line-height: 1.5; margin-bottom: 12px; }}
    .popover-footer {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; font-size: 11px; color: var(--text-muted); }}
    .popover-location {{
      color: #94a3b8;
      font-weight: 500;
      background: rgba(255, 255, 255, 0.04);
      padding: 4px 8px;
      border-radius: 6px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}
    .empty-state {{
      color: var(--text-muted);
      font-size: 12px;
      line-height: 1.55;
      border: 1px solid var(--border-color-subtle);
      border-radius: 8px;
      padding: 14px;
      background: rgba(255, 255, 255, 0.02);
    }}
    @media (max-width: 860px) {{
      body {{ overflow: auto; }}
      .app-container {{ flex-direction: column; height: auto; min-height: 100vh; }}
      .sidebar {{ width: 100%; flex-basis: auto; border-right: 0; border-bottom: 1px solid var(--border-color); }}
      .calendar-container {{ height: 78vh; min-height: 680px; }}
    }}
  </style>
</head>
<body>
  <div class="app-container">
    <aside class="sidebar">
      <div class="brand-section">
        <div class="logo-glow"></div>
        <h1 class="brand-title">Amoled Takvim</h1>
      </div>
      <div>
        <div class="week-label" id="week-label"></div>
        <div class="week-sublabel" id="week-sublabel"></div>
      </div>
      <div class="search-box">
        <input type="text" id="search-input" placeholder="Etkinlik, açıklama veya yer ara...">
      </div>
      <section>
        <div class="section-title">Kategoriler</div>
        <div class="filters-list" id="filters-list"></div>
      </section>
      <section>
        <div class="section-title">Özet Stats</div>
        <div class="stats-container" id="stats-container"></div>
      </section>
      <div class="empty-state" id="warnings-box" hidden></div>
    </aside>
    <main class="calendar-container">
      <div class="header-scroll" id="header-scroll">
        <div class="calendar-header-row" id="calendar-header-row"></div>
      </div>
      <div class="calendar-grid-scroll" id="calendar-scroll-body">
        <div class="calendar-grid-body">
          <div class="current-time-line" id="time-indicator"><div class="current-time-circle"></div></div>
          <div class="time-label-column" id="time-label-column"></div>
          <div class="grid-lines-layer" id="grid-lines-layer"></div>
          <div class="grid-columns-layer" id="columns-layer"></div>
        </div>
      </div>
    </main>
  </div>
  <div class="event-popover" id="event-popover"></div>
  <script>
    const DATA = {payload_json};
    let activeFilter = null;
    let searchQuery = "";
    const currentDate = new Date();

    function escapeHtml(value) {{
      return String(value ?? "").replace(/[&<>"']/g, ch => ({{"&":"&amp;","<":"&lt;",">":"&gt;","\\"":"&quot;","'":"&#039;"}}[ch]));
    }}
    function timeToMinutes(value) {{
      const [h, m] = value.split(":").map(Number);
      return h * 60 + m;
    }}
    function formatHours(minutes) {{
      return `${{(minutes / 60).toFixed(1)}} sa`;
    }}
    function categoryMeta(key) {{
      return DATA.categories[key] || {{ label: key, bg: "rgba(255,255,255,.08)", border: "#94a3b8", text: "#e2e8f0" }};
    }}
    function initHeader() {{
      document.documentElement.style.setProperty("--day-count", Math.max(DATA.days.length, 1));
      document.getElementById("week-label").textContent = DATA.weekLabel || "Plan Görünümü";
      document.getElementById("week-sublabel").textContent = `${{DATA.stats.eventCount}} etkinlik · ${{DATA.stats.dayCount}} gün · ${{formatHours(DATA.stats.totalMinutes)}} planlandı`;
      const row = document.getElementById("calendar-header-row");
      row.innerHTML = `<div class="header-cell"></div>` + DATA.days.map(day => `
        <div class="header-cell" data-day="${{day.index}}" data-iso="${{escapeHtml(day.dateIso || "")}}">
          <div class="day-name">${{escapeHtml(day.short)}}</div>
          <div class="day-number-wrapper">${{escapeHtml(day.number)}}</div>
        </div>
      `).join("");
      const columns = document.getElementById("columns-layer");
      columns.innerHTML = DATA.days.map(day => `<div class="day-column-events" data-day="${{day.index}}"></div>`).join("");
    }}
    function initGrid() {{
      const timeCol = document.getElementById("time-label-column");
      const gridLines = document.getElementById("grid-lines-layer");
      timeCol.innerHTML = "";
      gridLines.innerHTML = "";
      for (let i = 0; i <= 24; i++) {{
        if (i < 24) {{
          const label = document.createElement("div");
          label.className = "hour-label";
          label.innerHTML = `<span>${{String(i).padStart(2, "0")}}:00</span>`;
          timeCol.appendChild(label);
        }}
        const line = document.createElement("div");
        line.className = "grid-hour-row";
        gridLines.appendChild(line);
      }}
    }}
    function renderEvents() {{
      document.querySelectorAll(".day-column-events").forEach(col => col.innerHTML = "");
      DATA.events.forEach((evt, idx) => {{
        const startMin = timeToMinutes(evt.start);
        const endMin = timeToMinutes(evt.end);
        const duration = endMin - startMin;
        const meta = categoryMeta(evt.category);
        const card = document.createElement("div");
        card.className = "event-card";
        card.style.top = `calc(${{startMin}} * var(--min-scale))`;
        card.style.height = `calc(${{duration}} * var(--min-scale))`;
        card.style.zIndex = duration < 30 ? 2 : 1;
        card.style.backgroundColor = meta.bg;
        card.style.borderColor = meta.border;
        card.style.color = meta.text;
        card.dataset.index = idx;
        if (activeFilter && evt.category !== activeFilter) card.classList.add("dimmed");
        if (searchQuery) {{
          const q = searchQuery.toLocaleLowerCase("tr");
          const haystack = `${{evt.title}} ${{evt.desc}} ${{evt.loc}}`.toLocaleLowerCase("tr");
          if (!haystack.includes(q)) card.classList.add("dimmed");
          else if (!card.classList.contains("dimmed")) card.classList.add("highlighted");
        }}
        if (duration <= 25) {{
          card.classList.add("short-event");
          card.innerHTML = `<div class="event-card-short-content"><span class="event-card-title">${{escapeHtml(evt.title)}}</span><span class="event-card-time">${{evt.start}} - ${{evt.end}}</span></div>`;
        }} else {{
          card.innerHTML = `
            <div class="event-card-title">${{escapeHtml(evt.title)}}</div>
            <div class="event-card-time">${{escapeHtml(evt.start)}} - ${{escapeHtml(evt.end)}}</div>
            <div class="event-card-desc">${{escapeHtml(evt.desc)}}</div>
            ${{evt.loc ? `<div class="event-card-location">📍 ${{escapeHtml(evt.loc)}}</div>` : ""}}
          `;
        }}
        card.addEventListener("mouseenter", event => showPopover(event, evt));
        card.addEventListener("mouseleave", hidePopover);
        const column = document.querySelector(`.day-column-events[data-day="${{evt.day}}"]`);
        if (column) column.appendChild(card);
      }});
    }}
    function initFilters() {{
      const counts = {{}};
      DATA.events.forEach(evt => counts[evt.category] = (counts[evt.category] || 0) + 1);
      const list = document.getElementById("filters-list");
      list.innerHTML = Object.entries(DATA.categories).map(([key, meta]) => `
        <div class="filter-item" data-category="${{escapeHtml(key)}}">
          <div class="filter-label-group">
            <span class="filter-color" style="background-color:${{meta.border}}"></span>
            <span>${{escapeHtml(meta.label)}}</span>
          </div>
          <span class="filter-count">${{counts[key] || 0}}</span>
        </div>
      `).join("");
      list.querySelectorAll(".filter-item").forEach(item => {{
        item.addEventListener("click", () => {{
          activeFilter = activeFilter === item.dataset.category ? null : item.dataset.category;
          updateFilterUI();
          renderEvents();
        }});
      }});
    }}
    function updateFilterUI() {{
      document.querySelectorAll(".filter-item").forEach(item => item.classList.toggle("active", item.dataset.category === activeFilter));
    }}
    function initStats() {{
      const totals = {{}};
      DATA.events.forEach(evt => {{
        totals[evt.category] = (totals[evt.category] || 0) + timeToMinutes(evt.end) - timeToMinutes(evt.start);
      }});
      const rows = Object.entries(totals)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 6)
        .map(([key, minutes]) => {{
          const meta = categoryMeta(key);
          const percent = DATA.stats.totalMinutes ? Math.round((minutes / DATA.stats.totalMinutes) * 100) : 0;
          return `
            <div class="stat-row">
              <div class="stat-meta">
                <span class="stat-label">${{escapeHtml(meta.label)}}</span>
                <span class="stat-value">${{formatHours(minutes)}}</span>
              </div>
              <div class="stat-bar-outer"><div class="stat-bar-inner" style="background-color:${{meta.border}}; width:${{percent}}%"></div></div>
            </div>
          `;
        }});
      document.getElementById("stats-container").innerHTML = rows.join("") || `<div class="empty-state">Henüz etkinlik yok.</div>`;
    }}
    const popover = document.getElementById("event-popover");
    function eventStatus(evt) {{
      const day = DATA.days[evt.day];
      if (!day || !day.dateIso) return {{ text: "Planlandı", color: "#3b82f6" }};
      const todayIso = currentDate.toISOString().slice(0, 10);
      if (day.dateIso < todayIso) return {{ text: "Tamamlandı", color: "#10b981" }};
      if (day.dateIso > todayIso) return {{ text: "Gelecek Program", color: "#3b82f6" }};
      const nowMin = currentDate.getHours() * 60 + currentDate.getMinutes();
      const startMin = timeToMinutes(evt.start);
      const endMin = timeToMinutes(evt.end);
      if (nowMin >= endMin) return {{ text: "Bitti", color: "#10b981" }};
      if (nowMin < startMin) return {{ text: "Sırada", color: "#f59e0b" }};
      return {{ text: "Şu Anda Aktif", color: "#ef4444" }};
    }}
    function showPopover(event, evt) {{
      const rect = event.currentTarget.getBoundingClientRect();
      const meta = categoryMeta(evt.category);
      const status = eventStatus(evt);
      const duration = timeToMinutes(evt.end) - timeToMinutes(evt.start);
      popover.innerHTML = `
        <div class="popover-header">
          <span class="popover-badge" style="background-color:${{meta.border}}; color:#000">${{escapeHtml(meta.label)}}</span>
          <span style="font-size:11px; color:${{status.color}}; font-weight:700; margin-left:auto;">● ${{escapeHtml(status.text)}}</span>
        </div>
        <div class="popover-title">${{escapeHtml(evt.title)}}</div>
        <div class="popover-time">🕒 ${{escapeHtml(evt.start)}} - ${{escapeHtml(evt.end)}} <span style="color:var(--text-muted)">(${{duration}} dk)</span></div>
        <div class="popover-divider"></div>
        <div class="popover-body">${{escapeHtml(evt.desc || "Açıklama yok.")}}</div>
        <div class="popover-footer">
          ${{evt.loc ? `<div class="popover-location">📍 ${{escapeHtml(evt.loc)}}</div>` : "<div></div>"}}
          <strong style="color:${{status.color}}">${{escapeHtml(status.text)}}</strong>
        </div>
      `;
      popover.style.display = "block";
      const popoverWidth = Math.min(290, window.innerWidth - 24);
      const popoverHeight = popover.offsetHeight;
      let left = rect.right + 10;
      if (left + popoverWidth > window.innerWidth) left = rect.left - popoverWidth - 10;
      left = Math.max(12, left);
      let top = rect.top + rect.height / 2 - popoverHeight / 2;
      top = Math.max(10, Math.min(top, window.innerHeight - popoverHeight - 10));
      popover.style.left = `${{left}}px`;
      popover.style.top = `${{top}}px`;
      requestAnimationFrame(() => popover.classList.add("show"));
    }}
    function hidePopover() {{
      popover.classList.remove("show");
      popover.addEventListener("transitionend", function handler() {{
        if (!popover.classList.contains("show")) popover.style.display = "none";
        popover.removeEventListener("transitionend", handler);
      }});
    }}
    function updateCurrentTimeIndicator() {{
      const todayIso = currentDate.toISOString().slice(0, 10);
      const day = DATA.days.find(item => item.dateIso === todayIso);
      document.querySelectorAll(".header-cell").forEach(cell => cell.classList.remove("today"));
      document.querySelectorAll(".day-column-events").forEach(col => col.classList.remove("today-column"));
      if (!day) return;
      document.querySelector(`.header-cell[data-day="${{day.index}}"]`)?.classList.add("today");
      const todayColumn = document.querySelector(`.day-column-events[data-day="${{day.index}}"]`);
      todayColumn?.classList.add("today-column");
      const indicator = document.getElementById("time-indicator");
      const currentMin = currentDate.getHours() * 60 + currentDate.getMinutes();
      indicator.style.display = "block";
      indicator.style.top = `calc(${{currentMin}} * var(--min-scale))`;
      if (todayColumn) {{
        const scroll = document.getElementById("calendar-scroll-body");
        const colRect = todayColumn.getBoundingClientRect();
        const gridRect = scroll.getBoundingClientRect();
        indicator.querySelector(".current-time-circle").style.left = `${{colRect.left - gridRect.left + scroll.scrollLeft - 70}}px`;
      }}
    }}
    function scrollToUsefulTime() {{
      const scroll = document.getElementById("calendar-scroll-body");
      const first = DATA.events.reduce((min, evt) => Math.min(min, timeToMinutes(evt.start)), 24 * 60);
      const target = Math.max(0, first - 60) * 1.333333;
      scroll.scrollTop = target;
    }}
    function initWarnings() {{
      if (!DATA.warnings.length) return;
      const box = document.getElementById("warnings-box");
      box.hidden = false;
      box.innerHTML = `<strong>Parse notları</strong><br>${{DATA.warnings.map(escapeHtml).join("<br>")}}`;
    }}
    document.getElementById("search-input").addEventListener("input", event => {{
      searchQuery = event.target.value;
      renderEvents();
    }});
    const headerScroll = document.getElementById("header-scroll");
    const bodyScroll = document.getElementById("calendar-scroll-body");
    bodyScroll.addEventListener("scroll", () => {{ headerScroll.scrollLeft = bodyScroll.scrollLeft; }});
    headerScroll.addEventListener("scroll", () => {{ bodyScroll.scrollLeft = headerScroll.scrollLeft; }});
    window.addEventListener("DOMContentLoaded", () => {{
      initHeader();
      initGrid();
      initFilters();
      initStats();
      renderEvents();
      updateCurrentTimeIndicator();
      initWarnings();
      scrollToUsefulTime();
      setInterval(updateCurrentTimeIndicator, 60000);
    }});
  </script>
</body>
</html>
"""


def default_output_path(input_path: Optional[Path]) -> Path:
    base_dir = Path.cwd() / ".context" / "amoled-calendar"
    base_dir.mkdir(parents=True, exist_ok=True)
    stem = input_path.stem if input_path else "schedule"
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return base_dir / f"{slugify(stem)}-{timestamp}.html"


def open_html(path: Path) -> None:
    try:
        if sys.platform == "darwin":
            subprocess.run(["open", str(path)], check=False)
        else:
            webbrowser.open(path.resolve().as_uri())
    except Exception as exc:
        print(f"Warning: could not open browser: {exc}", file=sys.stderr)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Render free-form Turkish schedule text as an AMOLED calendar HTML file.")
    parser.add_argument("input", nargs="?", help="Input markdown/text file. Reads stdin when omitted or '-'.")
    parser.add_argument("--output", "-o", help="Output HTML path. Defaults to .context/amoled-calendar/<input>-timestamp.html")
    parser.add_argument("--no-open", action="store_true", help="Do not open the generated HTML file.")
    args = parser.parse_args(argv)

    input_path: Optional[Path] = None
    if args.input and args.input != "-":
        input_path = Path(args.input)
        text = input_path.read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    days, events, warnings = parse_schedule(text)
    if not events:
        print("No valid event lines were parsed. Expected lines like `08:00 - 09:00` | **Title** - description @ [Location].", file=sys.stderr)
        return 2
    if not days:
        print("No day headings were parsed.", file=sys.stderr)
        return 2

    output_path = Path(args.output) if args.output else default_output_path(input_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_html(days, events, warnings), encoding="utf-8")

    print(f"Parsed days: {len(days)}")
    print(f"Parsed events: {len(events)}")
    if warnings:
        print("Warnings:")
        for warning in warnings:
            print(f"- {warning}")
    print(f"Output: {output_path.resolve()}")

    if not args.no_open:
        open_html(output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
