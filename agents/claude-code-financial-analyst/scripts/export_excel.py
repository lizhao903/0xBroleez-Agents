#!/usr/bin/env python3
"""把 DCF 模型写进 Excel —— 用真公式，不是写死的数（配套视频 E4「可复算、可审计」）。

关键：单元格里放的是 Excel 公式（=B2*(1+B3) 这种），不是算好的数字。
打开 Excel 点任意一个估值单元格，就能看到它到底引用了哪几条假设、怎么算出来的。
换一个人，拿你的假设，能跑出一模一样的结果 —— 这就是可审计。

依赖：openpyxl（见 requirements.txt）。
⚠️ 假设为【示例 / 虚构】。本脚本仅为工具教学，不构成投资建议。
"""
from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from dcf_valuation import Assumptions


def build_workbook(a: Assumptions) -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.title = "DCF"

    bold = Font(bold=True)
    head_fill = PatternFill("solid", fgColor="DCE6F1")

    # --- 假设区（所有数字的唯一来源，改这里全表重算）---
    ws["A1"] = "假设（改这里，下方全部重算）"
    ws["A1"].font = bold
    ws["A1"].fill = head_fill
    rows = [
        ("基期自由现金流(亿元)", a.base_fcf),
        ("增长率", a.growth_rate),
        ("WACC", a.wacc),
        ("永续增长率", a.terminal_growth),
        ("预测期(年)", a.forecast_years),
        ("净负债(亿元)", a.net_debt),
        ("总股本(亿股)", a.shares),
    ]
    for i, (label, val) in enumerate(rows, start=2):
        ws.cell(row=i, column=1, value=label)
        ws.cell(row=i, column=2, value=val)
    # 命名引用，公式更可读
    refs = {
        "base_fcf": "$B$2", "growth": "$B$3", "wacc": "$B$4",
        "tg": "$B$5", "net_debt": "$B$7", "shares": "$B$8",
    }

    # --- 逐年现金流现值（公式版，点开可见来源）---
    start = 11
    ws.cell(row=start, column=1, value="年").font = bold
    ws.cell(row=start, column=2, value="FCF").font = bold
    ws.cell(row=start, column=3, value="折现因子").font = bold
    ws.cell(row=start, column=4, value="现值PV").font = bold
    for n in range(1, a.forecast_years + 1):
        r = start + n
        # FCF：上一年 FCF × (1+增长率)；第一年由基期推
        prev = f"B{r-1}" if n > 1 else refs["base_fcf"]
        ws.cell(row=r, column=1, value=n)
        ws.cell(row=r, column=2, value=f"={prev}*(1+{refs['growth']})")
        ws.cell(row=r, column=3, value=f"=(1+{refs['wacc']})^A{r}")
        ws.cell(row=r, column=4, value=f"=B{r}/C{r}")

    last = start + a.forecast_years
    # --- 汇总（全是公式，可逐层下钻审计）---
    s = last + 2
    ws.cell(row=s, column=1, value="显式期现值合计").font = bold
    ws.cell(row=s, column=2, value=f"=SUM(D{start+1}:D{last})")
    ws.cell(row=s + 1, column=1, value="永续值(第N年末)")
    ws.cell(row=s + 1, column=2,
            value=f"=B{last}*(1+{refs['tg']})/({refs['wacc']}-{refs['tg']})")
    ws.cell(row=s + 2, column=1, value="永续部分现值")
    ws.cell(row=s + 2, column=2, value=f"=B{s+1}/(1+{refs['wacc']})^{a.forecast_years}")
    ws.cell(row=s + 3, column=1, value="企业价值EV").font = bold
    ws.cell(row=s + 3, column=2, value=f"=B{s}+B{s+2}")
    ws.cell(row=s + 4, column=1, value="股权价值").font = bold
    ws.cell(row=s + 4, column=2, value=f"=B{s+3}-{refs['net_debt']}")
    ws.cell(row=s + 5, column=1, value="每股价值(元)").font = bold
    ws.cell(row=s + 5, column=2, value=f"=B{s+4}/{refs['shares']}")

    ws.cell(row=s + 7, column=1,
            value="本表为工具教学/工程演示，假设为示例数字，不构成投资建议。")
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 16
    return wb


def main(out_path: str = "out/dcf_model.xlsx") -> None:
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    wb = build_workbook(Assumptions())
    wb.save(out)
    print(f"已写出可复算 Excel 模型：{out}")
    print("打开后点任意估值单元格，可见它引用的假设与公式 —— 可复算、可审计。")


if __name__ == "__main__":
    main()
