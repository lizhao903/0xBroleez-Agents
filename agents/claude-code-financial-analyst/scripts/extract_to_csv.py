#!/usr/bin/env python3
"""把抽出来的三张表落成干净的结构化 CSV（配套视频 E3「啃财报」最后一步）。

供 extract-financials skill 调用：Agent 读 PDF 抽完科目后，把每行
（报表 / 科目 / 本期 / 上期 / 同比 / 单位 / 来源页码）交给本脚本统一落盘。
下游建模脚本（dcf_valuation / comparable_valuation）可直接读这份 CSV。

⚠️ 工具教学，不构成投资建议。CSV 里每个原始科目都必须带『来源页码』，衍生指标标『计算所得』。
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

# CSV 列定义 —— 来源列是硬约束，不许留空（查不到就写「无公开披露」）
FIELDS = ["statement", "item", "current", "previous", "yoy", "unit", "source_page", "note"]

# 600036 FY2024 示例行（真实披露口径，带页码）——演示 CSV 长什么样
DEMO_ROWS = [
    {"statement": "利润表", "item": "营业收入", "current": 3374.88, "previous": 3391.23,
     "yoy": "-0.48%", "unit": "亿元", "source_page": "第137页·合并利润表", "note": "原始披露"},
    {"statement": "利润表", "item": "归母净利润", "current": 1483.91, "previous": 1465.99,
     "yoy": "+1.22%", "unit": "亿元", "source_page": "第137页·合并利润表", "note": "原始披露"},
    {"statement": "资产负债表", "item": "资产总额", "current": 121520.36, "previous": 110285.0,
     "yoy": "+10.19%", "unit": "亿元", "source_page": "第133页·合并资产负债表", "note": "原始披露"},
]


def write_csv(rows: list[dict], out_path: str) -> Path:
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    for r in rows:
        missing = [k for k in ("statement", "item", "source_page") if not r.get(k)]
        if missing:
            raise ValueError(f"行缺必填字段 {missing}（来源页码不许留空）：{r}")
    with out.open("w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig 让 Excel 不乱码
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    return out


def main() -> None:
    p = argparse.ArgumentParser(description="三张表结构化数据 → CSV")
    p.add_argument("--rows-json", help="一个 JSON 文件，内含 list[dict]（字段见 FIELDS）；不传则写示例数据")
    p.add_argument("-o", "--out", default="out/financials.csv")
    args = p.parse_args()

    rows = json.loads(Path(args.rows_json).read_text(encoding="utf-8")) if args.rows_json else DEMO_ROWS
    out = write_csv(rows, args.out)
    print(f"已写出结构化财务数据：{out}（{len(rows)} 行）")
    print("每个原始科目带来源页码，衍生指标标计算所得 —— 下游可直接建模。")


if __name__ == "__main__":
    main()
