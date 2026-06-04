#!/usr/bin/env python3
"""现金流折现估值（DCF）· 代码即模型（配套视频 E4「建模」）。

设计哲学：
- 假设全部摆在最上面，每条都摆明 —— 改任何一条假设当场重算。
- 不是 Excel 里藏着的公式，是一段你能读、能改、能复算的程序。
- 估值不是一个准数，是一个区间 —— 所以本脚本同时产出敏感性矩阵。

⚠️ 下面的假设数字均为【示例 / 虚构，仅作演示】。真实使用时换成你自己取证后的假设。
   本脚本仅为工具教学，不构成投资建议。
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Assumptions:
    """DCF 的全部假设 —— 每一条都摆在明面上。"""
    base_fcf: float = 1000.0          # 基期自由现金流（亿元）· 示例
    growth_rate: float = 0.08         # 预测期现金增长率（8%）· 示例
    wacc: float = 0.10                # 加权平均资本成本 WACC（10%）· 示例
    terminal_growth: float = 0.02     # 永续增长率（2%）· 示例
    forecast_years: int = 5           # 显式预测期年数
    net_debt: float = 0.0             # 净负债（亿元），股权价值 = 企业价值 − 净债 · 示例
    shares: float = 252.2             # 总股本（亿股），用于折算每股价值 · 600036 示例

    def validate(self) -> None:
        # 永续增长率必须小于 WACC，否则永续值公式发散（模型无意义）
        if self.terminal_growth >= self.wacc:
            raise ValueError(
                f"永续增长率({self.terminal_growth:.1%}) 必须小于 WACC({self.wacc:.1%})，"
                "否则永续值发散。"
            )


@dataclass
class DCFResult:
    enterprise_value: float           # 企业价值（亿元）
    equity_value: float               # 股权价值（亿元）
    per_share: float                  # 每股价值（元）
    pv_explicit: float                # 显式期现金流现值合计
    pv_terminal: float                # 永续部分现值
    yearly: list = field(default_factory=list)  # 逐年明细，便于审计


def run_dcf(a: Assumptions) -> DCFResult:
    """把未来每一年的现金，按 WACC 折回今天，再加上永续部分。"""
    a.validate()
    pv_explicit = 0.0
    yearly = []
    fcf = a.base_fcf
    for year in range(1, a.forecast_years + 1):
        fcf *= (1 + a.growth_rate)                 # 当年现金流
        discount = (1 + a.wacc) ** year            # 折现因子
        pv = fcf / discount                        # 折回今天的现值
        pv_explicit += pv
        yearly.append({"year": year, "fcf": fcf, "discount_factor": discount, "pv": pv})

    # 永续值（Gordon 增长模型）：第 N 年末的永续价值，再折回今天
    last_fcf = yearly[-1]["fcf"]
    terminal_value = last_fcf * (1 + a.terminal_growth) / (a.wacc - a.terminal_growth)
    pv_terminal = terminal_value / ((1 + a.wacc) ** a.forecast_years)

    ev = pv_explicit + pv_terminal
    equity = ev - a.net_debt
    per_share = equity / a.shares if a.shares else float("nan")
    return DCFResult(ev, equity, per_share, pv_explicit, pv_terminal, yearly)


def sensitivity(a: Assumptions, waccs: list[float], growths: list[float]) -> list[list[float]]:
    """敏感性分析：横轴不同 WACC，纵轴不同增长率，交叉点填每股估值。
    一眼看出 WACC 高一点估值掉多少、增长率乐观一点又能撑多高。"""
    matrix = []
    for g in growths:
        row = []
        for w in waccs:
            trial = Assumptions(**{**a.__dict__, "growth_rate": g, "wacc": w})
            row.append(round(run_dcf(trial).per_share, 2))
        matrix.append(row)
    return matrix


def _print_report(a: Assumptions) -> None:
    res = run_dcf(a)
    print("=== DCF 估值（示例数字，仅作演示）===")
    print(f"假设：增长率 {a.growth_rate:.1%} | WACC {a.wacc:.1%} | "
          f"永续增长 {a.terminal_growth:.1%} | 预测期 {a.forecast_years} 年")
    print("\n逐年现金流现值（可审计）：")
    for r in res.yearly:
        print(f"  第{r['year']}年  FCF={r['fcf']:.1f}  折现因子={r['discount_factor']:.4f}  现值={r['pv']:.1f}")
    print(f"\n显式期现值合计：{res.pv_explicit:.1f} 亿元")
    print(f"永续部分现值：  {res.pv_terminal:.1f} 亿元")
    print(f"企业价值 EV：   {res.enterprise_value:.1f} 亿元")
    print(f"股权价值：      {res.equity_value:.1f} 亿元")
    print(f"每股价值：      {res.per_share:.2f} 元")

    print("\n=== 敏感性矩阵 · 每股估值（行=增长率，列=WACC）===")
    waccs = [0.08, 0.09, 0.10, 0.11, 0.12]
    growths = [0.04, 0.06, 0.08, 0.10, 0.12]
    matrix = sensitivity(a, waccs, growths)
    print("growth\\wacc " + "  ".join(f"{w:>7.0%}" for w in waccs))
    for g, row in zip(growths, matrix):
        print(f"   {g:>5.0%}    " + "  ".join(f"{v:>7.2f}" for v in row))
    print("\n结论：估值从来不是一个准数，是一个区间。WACC 动一个百分点，结果可能差出一大截。")
    print("提醒：假设由你定，垃圾进垃圾出。本内容为工具教学，不构成投资建议。")


if __name__ == "__main__":
    _print_report(Assumptions())
