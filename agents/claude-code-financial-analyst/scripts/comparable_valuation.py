#!/usr/bin/env python3
"""可比公司估值（配套视频 E4「建模」第二套）。

思路换一个：不算未来，看市场上同行现在卖什么价。
抓几个同行的估值倍数（PE 市盈率 / PB 市净率 / EV-EBITDA），取中位数，
套到目标公司的财务数字上，算出一个估值区间。

两套方法对照：DCF 给一个区间，可比公司给一个区间，两边能不能对上，本身就是信号。

⚠️ 倍数与财务数字均为【示例 / 虚构，仅作演示】。本脚本仅为工具教学，不构成投资建议。
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass


@dataclass
class Peer:
    name: str
    pe: float          # 市盈率
    pb: float          # 市净率
    ev_ebitda: float   # 企业价值 / 息税折旧摊销前利润


@dataclass
class TargetFinancials:
    net_income: float   # 归母净利润（亿元）· 用于 PE 法
    book_value: float   # 净资产（亿元）· 用于 PB 法
    ebitda: float       # EBITDA（亿元）· 用于 EV/EBITDA 法
    net_debt: float     # 净负债（亿元）· EV 法回推股权价值用
    shares: float       # 总股本（亿股）


def median_multiples(peers: list[Peer]) -> dict[str, float]:
    """取同行各倍数的中位数（中位数比均值抗极端值）。"""
    return {
        "pe": statistics.median(p.pe for p in peers),
        "pb": statistics.median(p.pb for p in peers),
        "ev_ebitda": statistics.median(p.ev_ebitda for p in peers),
    }


def value_by_multiples(t: TargetFinancials, m: dict[str, float]) -> dict[str, float]:
    """把中位数倍数套到目标公司财务上，得到三种口径的股权价值（亿元）。"""
    eq_pe = m["pe"] * t.net_income                       # PE 法直接给股权价值
    eq_pb = m["pb"] * t.book_value                       # PB 法直接给股权价值
    ev = m["ev_ebitda"] * t.ebitda                       # EV/EBITDA 先给企业价值
    eq_ev = ev - t.net_debt                              # 再扣净债回推股权价值
    return {"PE 法": eq_pe, "PB 法": eq_pb, "EV/EBITDA 法": eq_ev}


def _print_report(peers: list[Peer], t: TargetFinancials) -> None:
    m = median_multiples(peers)
    print("=== 可比公司估值（示例数字，仅作演示）===")
    print("同行倍数中位数：" + " | ".join(f"{k.upper()}={v:.2f}" for k, v in m.items()))
    equities = value_by_multiples(t, m)
    print("\n三种口径的股权价值（亿元）：")
    for label, eq in equities.items():
        print(f"  {label:<14} {eq:>10.1f}   每股 {eq / t.shares:>7.2f} 元")
    lo, hi = min(equities.values()), max(equities.values())
    print(f"\n估值区间：{lo:.1f} ~ {hi:.1f} 亿元  "
          f"（每股 {lo / t.shares:.2f} ~ {hi / t.shares:.2f} 元）")
    print("提醒：可比公司法依赖『同行可比』与『市场定价合理』两个前提。")
    print("本内容为工具教学，不构成投资建议。")


if __name__ == "__main__":
    demo_peers = [
        Peer("同行 A", pe=6.0, pb=0.75, ev_ebitda=5.5),
        Peer("同行 B", pe=6.8, pb=0.82, ev_ebitda=6.1),
        Peer("同行 C", pe=7.2, pb=0.90, ev_ebitda=6.4),
    ]
    demo_target = TargetFinancials(
        net_income=1483.91,   # 600036 FY2024 归母净利润（亿元）· 真实披露
        book_value=11300.0,   # 净资产（亿元）· 示例
        ebitda=2000.0,        # EBITDA（亿元）· 示例
        net_debt=0.0,
        shares=252.2,         # 总股本（亿股）· 600036
    )
    _print_report(demo_peers, demo_target)
