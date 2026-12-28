#!/usr/bin/env python3
"""
Builds data.js for the offline interactive study dashboard (index.html)
from units/unit-*.md, missions/day-*.md, and progress.json.
"""
import glob
import json
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TRACKS = [
    {"id": 1, "name": "Track 1. 정보보안 & 네트워크", "subtitle": "최우선 공략 · 진단 약점 집중", "range": (1, 6)},
    {"id": 2, "name": "Track 2. 소프트웨어 공학 · 테스트 · 디자인 패턴", "subtitle": "채점 키워드 1:1 암기", "range": (7, 12)},
    {"id": 3, "name": "Track 3. OS · DB 설계 · SQL 함정", "subtitle": "계산형 + ANSI 표준 문법", "range": (13, 18)},
    {"id": 4, "name": "Track 4. C / Java / Python 낚시 코드 & 실전", "subtitle": "실무자 만점 굳히기", "range": (19, 24)},
]


def parse_unit(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    fname = os.path.basename(filepath)
    m_num = re.search(r"unit-(\d+)\.md", fname)
    num = int(m_num.group(1)) if m_num else 0

    # Title
    m_title = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    title = m_title.group(1).strip() if m_title else f"Unit {num:02d}"

    # Meta quote line
    m_meta = re.search(r"^>\s*(.+)$", text, re.MULTILINE)
    meta = m_meta.group(1).strip() if m_meta else ""

    # Extract flashcards JSON from section 5
    flashcards = []
    sec5_match = re.search(r"^##\s*5\..*$", text, re.MULTILINE)
    content_without_sec5 = text[:sec5_match.start()].strip() if sec5_match else text
    if sec5_match:
        sec5_text = text[sec5_match.start():]
        json_match = re.search(r"```(?:json)?\s*(\[[\s\S]*?\])\s*```", sec5_text)
        if json_match:
            try:
                flashcards = json.loads(json_match.group(1))
            except json.JSONDecodeError:
                flashcards = []

    # Split section 4 (정답 및 해설)
    sec4_match = re.search(r"^##\s*4\..*$", content_without_sec5, re.MULTILINE)
    if sec4_match:
        body_md = content_without_sec5[:sec4_match.start()].strip()
        answers_md = content_without_sec5[sec4_match.start():].strip()
    else:
        body_md = content_without_sec5
        answers_md = ""

    track_id = 1
    for t in TRACKS:
        if t["range"][0] <= num <= t["range"][1]:
            track_id = t["id"]
            break

    return {
        "id": f"unit-{num:02d}",
        "num": num,
        "trackId": track_id,
        "title": title,
        "meta": meta,
        "bodyMd": body_md,
        "answersMd": answers_md,
        "flashcards": flashcards,
        "file": f"units/{fname}",
    }


def parse_mission(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    fname = os.path.basename(filepath)
    m_num = re.search(r"day-(\d+)\.md", fname)
    day = int(m_num.group(1)) if m_num else 1

    m_title = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    title = m_title.group(1).strip() if m_title else f"Day {day} Mission"

    ans_match = re.search(r"^##\s*(?:\[)?정답\s*및\s*해설.*$", text, re.MULTILINE)
    if ans_match:
        body_md = text[:ans_match.start()].strip()
        answers_md = text[ans_match.start():].strip()
    else:
        body_md = text
        answers_md = ""

    return {
        "id": f"day-{day:02d}",
        "day": day,
        "title": title,
        "bodyMd": body_md,
        "answersMd": answers_md,
        "file": f"missions/{fname}",
    }


def main():
    progress_path = os.path.join(BASE_DIR, "progress.json")
    progress = {}
    if os.path.exists(progress_path):
        with open(progress_path, "r", encoding="utf-8") as f:
            progress = json.load(f)

    unit_files = sorted(glob.glob(os.path.join(BASE_DIR, "units", "unit-*.md")))
    units = [parse_unit(p) for p in unit_files]

    mission_files = sorted(glob.glob(os.path.join(BASE_DIR, "missions", "day-*.md")))
    missions = [parse_mission(p) for p in mission_files]

    all_flashcards = []
    for u in units:
        for fc in u["flashcards"]:
            if isinstance(fc, dict) and "q" in fc and "a" in fc:
                all_flashcards.append({
                    "unitId": u["id"],
                    "unitNum": u["num"],
                    "trackId": u["trackId"],
                    "q": fc["q"],
                    "a": fc["a"],
                })

    data = {
        "progress": progress,
        "tracks": TRACKS,
        "units": units,
        "missions": missions,
        "flashcards": all_flashcards,
    }

    out_path = os.path.join(BASE_DIR, "data.js")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("window.STUDY_DATA = ")
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write(";\n")

    json_out_path = os.path.join(BASE_DIR, "data.json")
    with open(json_out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)

    print(f"Built {out_path} & {json_out_path}: {len(units)} units, {len(missions)} missions, {len(all_flashcards)} flashcards.")


if __name__ == "__main__":
    main()
