#!/usr/bin/env python3
"""把「9月10月余位表」xlsx 解析成可搜索的记录，生成 data.js。

用法: python3 build.py [source.xlsx]
"""
import json
import re
import sys
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "source.xlsx"
OUT = HERE / "data.js"

DATE_O_RE = re.compile(r"^(\d{1,2})\.(\d{1,2})[Oo]$")


def clean(x):
    if x is None:
        return ""
    s = str(x).replace("\u00a0", " ")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def norm_date(s):
    s = clean(s)
    m = DATE_O_RE.match(s)
    if m:
        return f"{m.group(1)}.{m.group(2).replace('O', '0').replace('o', '0')}"
    return s


def main():
    wb = openpyxl.load_workbook(SRC, data_only=True)
    ws = wb.active
    max_row, max_col = ws.max_row, ws.max_column
    grid = [[ws.cell(r, c).value for c in range(1, max_col + 1)] for r in range(1, max_row + 1)]

    # 把合并单元格的值铺到整个合并区域
    for rng in ws.merged_cells.ranges:
        v = ws.cell(rng.min_row, rng.min_col).value
        for r in range(rng.min_row, rng.max_row + 1):
            for c in range(rng.min_col, rng.max_col + 1):
                grid[r - 1][c - 1] = v

    # 大标题行：A..J 整行合并的「superior/deluxe/luxury 9.10月余位」
    section_rows = {}
    for rng in ws.merged_cells.ranges:
        if rng.min_col == 1 and rng.max_col >= 9:
            name = clean(ws.cell(rng.min_row, 1).value)
            if name:
                section_rows[rng.min_row] = name

    categories = {}
    for row, name in section_rows.items():
        key = name.split()[0].strip().lower()
        categories[row] = key

    records = []
    seen = set()
    section = ""
    # 同一条船的「日期」列偶尔留空（属于上一行日期的合并块），按船+月份向下继承
    last_date = {}
    blank_date = []

    for r in range(1, max_row + 1):
        if r in section_rows:
            section = categories[r]
            continue
        row = grid[r - 1]
        sep_date, sep_cabin, sep_avail = clean(row[1]), clean(row[2]), clean(row[4])
        oct_date, oct_cabin, oct_avail = clean(row[5]), clean(row[6]), clean(row[9])

        # 跳过表头行（9月 / 余量 / 10月 / 余量）
        if sep_date == "9月" or oct_date == "10月":
            continue

        vessel = clean(row[0])
        if not vessel:
            continue
        if vessel == "无船期" or vessel in ("9月", "10月"):
            continue
        # 跳过整行都是大标题的情况（已由 section_rows 处理）
        if vessel.lower().startswith(("superior", "deluxe", "luxury")) and "余位" in vessel:
            continue

        for month, date, cabin, avail in (
            ("9月", sep_date, sep_cabin, sep_avail),
            ("10月", oct_date, oct_cabin, oct_avail),
        ):
            date = norm_date(date)
            if not (date or cabin or avail):
                continue
            if not date and (cabin or avail) and last_date.get((section, vessel, month)):
                date = last_date[(section, vessel, month)]
            if date and date not in ("全满", "无船期"):
                last_date[(section, vessel, month)] = date
            if date == "全满" or (not date and cabin == "全满") or (not date and avail == "全满"):
                state = "全满"
                date = cabin = avail = ""
            elif date == "无船期" or cabin == "无船期" or avail == "无船期":
                state = "无船期"
                date = cabin = avail = ""
            else:
                state = "余位"
                if not date:
                    blank_date.append((r, month, vessel, cabin, avail))
            key = (section, vessel, month, date, cabin, avail, state)
            if key in seen:
                continue
            seen.add(key)
            records.append(
                {
                    "cat": section,
                    "vessel": vessel,
                    "month": month,
                    "date": date,
                    "cabin": cabin,
                    "avail": avail,
                    "state": state,
                }
            )

    if blank_date:
        print("WARN: rows with blank date but content:", file=sys.stderr)
        for item in blank_date[:40]:
            print("  ", item, file=sys.stderr)

    payload = {
        "updated": "9.8",
        "title": "9-10月邮轮余位表",
        "records": records,
    }
    OUT.write_text("window.YUWEI_DATA = " + json.dumps(payload, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"wrote {OUT} with {len(records)} records")
    from collections import Counter
    print("by month:", Counter(x["month"] for x in records))
    print("by state:", Counter(x["state"] for x in records))


if __name__ == "__main__":
    main()
