# claude-code-financial-analyst

> 用 **Claude Code** 把一个金融分析师的活——接数据、啃财报、建模、研究、出报告、核验——一步步搭成可复现的 Agent。
> 这是视频系列「用 Claude Code 做一个金融分析师」(E1–E8) 的**配套代码仓库**：clone 下来，按下面步骤装好环境配好 MCP，就能照着视频从零跑一遍。
>
> ⚠️ **工具教学 / 工程演示，不构成任何投资建议**。演示标的招商银行 600036 的行情为录制时点快照、财报为历史披露（FY2024），非实时投资依据；脚本里的估值假设均为示例 / 虚构。

---

## 这个 Agent 是什么

一个分析师真正在干的活拆开看就六步，本 Agent 把其中重复的体力活交给 Claude Code，**判断仍由人来下**：

| 分析师的活 | Claude Code 怎么干 | 对应视频 | 本仓库里的体现 |
|---|---|---|---|
| 找数据 / 接行情 | MCP 标准接口拉真行情、财报 | E2 武装 | [`.mcp.json`](.mcp.json) · akshare-one |
| 啃财报 | 读 PDF → 三张表 + 标页码 + 同比 | E3 啃财报 | skill [`extract-financials`](.claude/skills/extract-financials/SKILL.md) · [`scripts/extract_to_csv.py`](scripts/extract_to_csv.py) |
| 建模估值 | 写可复算 DCF / 可比公司估值 | E4 建模 | [`scripts/dcf_valuation.py`](scripts/dcf_valuation.py) · [`scripts/comparable_valuation.py`](scripts/comparable_valuation.py) · [`scripts/export_excel.py`](scripts/export_excel.py) |
| 行业研究 | 多源检索 + 交叉核对去幻觉 | E5 研究 | `CLAUDE.md` 取数/留白/不和稀泥规矩 |
| 出报告 | 数据 → 一页纸投研 memo | E6 出活 | skill [`onepager-memo`](.claude/skills/onepager-memo/SKILL.md) |
| 核验 / 红线 | 验数字、定边界、守合规 | E7 核验 | `CLAUDE.md` 合规红线 + 可追溯约束 |

---

## 目录结构

```
claude-code-financial-analyst/
├── README.md            # 本文件：全部配置说明 + 复现步骤
├── CLAUDE.md            # ★ Agent 人设 / 数据口径 / 取数防幻觉 / 合规红线（打开目录自动加载）
├── .mcp.json            # 接 akshare-one 金融数据 MCP（免 token）
├── .claude/
│   ├── settings.json    # 权限边界：本地文件读权限 + 联网检索开关 + deny 红线
│   └── skills/          # ★ 随 Agent 走、不进通用 SKILL 库的两个 skill
│       ├── extract-financials/SKILL.md   # 财报 PDF → 结构化三张表
│       └── onepager-memo/SKILL.md        # 一页纸投研备忘录五块结构
├── scripts/
│   ├── dcf_valuation.py          # DCF 估值 + 敏感性矩阵（代码即模型）
│   ├── comparable_valuation.py   # 可比公司估值（PE/PB/EV-EBITDA 中位数）
│   ├── export_excel.py           # 把 DCF 写成带活公式的 Excel（可复算、可审计）
│   └── extract_to_csv.py         # 三张表 → 结构化 CSV（带来源页码）
├── data/                # 放你的财报 PDF（不入库）
├── requirements.txt     # Python 依赖（仅 openpyxl）
├── pyproject.toml       # uv 项目级隔离
└── setup.sh             # 一键装环境（调用仓库级 scripts/setup-env.sh）
```

---

## 快速复现（从零跑一遍）

### 1 · 装环境（项目级隔离，不碰 conda base）

```bash
cd agents/claude-code-financial-analyst
./setup.sh                    # uv 建 .venv 并装 openpyxl
```

### 2 · 接金融数据 MCP（E2 武装，免 token）

```bash
claude mcp add akshare-one -- uvx akshare-one-mcp
```

也可直接用随附的 [`.mcp.json`](.mcp.json)——用 Claude Code 打开本目录即识别。暴露的真实工具：
`get_realtime_data` / `get_hist_data` / `get_basic_info` / `get_income_statement` /
`get_balance_sheet` / `get_cash_flow` / `get_financial_metrics`（symbol 直接传 `"600036"`，不带前缀）。

### 3 · 放数据 + 配权限

把财报 PDF 丢进 [`data/`](data/)。权限边界写在 [`.claude/settings.json`](.claude/settings.json)：
文件读权限只开到工作目录内，联网检索 `WebSearch/WebFetch` 是开关（研究时放开，不想它乱跑就移到 deny）。

### 4 · 用 Claude Code 打开本目录

`CLAUDE.md`（人设 + 口径 + 红线）与 `.claude/`（权限 + 两个 skill）会自动加载，
后续所有输出都按规矩走。试一句：「拉招商银行 600036 最新行情，并把 data 里的年报抽成三张表，每个数标页码」。

### 5 · 跑脚本（E4 建模）

```bash
./.venv/bin/python scripts/dcf_valuation.py        # DCF + 敏感性矩阵
./.venv/bin/python scripts/comparable_valuation.py # 可比公司估值区间
./.venv/bin/python scripts/export_excel.py         # 生成 out/dcf_model.xlsx（点开看活公式）
./.venv/bin/python scripts/extract_to_csv.py       # 三张表 → out/financials.csv
```

---

## 核心配置说明

### CLAUDE.md —— 把它调教成分析师的根

最关键的一份。把「人设 + 数据口径 + 取数防幻觉 + 可追溯 + 合规红线」写死，它后面所有输出都照这套走。
几条硬约束：币种统一人民币、金额统一亿元、默认合并报表口径（绝不与母公司报表混）、
每个数字要么带来源要么明说没查到、查不到就留白、多源打架并列标注不取平均、关键数字附「来源/口径/置信度」。
红线：不荐股、标明机器生成、不承诺收益、拍板/签字/当成投资决定这三件事只能由人来做。详见 [`CLAUDE.md`](CLAUDE.md)。

### 两个随附 skill —— 不进通用 SKILL 库

[`extract-financials`](.claude/skills/extract-financials/SKILL.md) 与
[`onepager-memo`](.claude/skills/onepager-memo/SKILL.md) 是**只服务于这个 Agent** 的项目级 skill，
随仓库走、跟着 Agent 现场一起复现。它们**刻意不收录进** [`0xBroleez-SKILLS`](https://github.com/lizhao903/0xBroleez-SKILLS) 通用 skill 库——
因为它们绑定本 Agent 的口径与红线，不追求跨项目通用。要在本机临时启用，可软链到 `~/.claude/skills/`，
但**不要**把它们提交进 SKILLS 仓库。

### 脚本设计哲学（E4 的核心）

- **代码即模型**：假设全摆在最上面，改一条当场重算；不是 Excel 里藏着的公式。
- **可复算、可审计**：`export_excel.py` 写进 Excel 的是**活公式**（如 `=$B$2*(1+$B$3)`）不是算好的数，
  点开任意单元格能看到它引用了哪几条假设。换个人拿同样假设能跑出一模一样的结果。
- **估值是区间不是点**：`dcf_valuation.py` 自带 WACC × 增长率敏感性矩阵。
- **垃圾进垃圾出**：假设由人定，脚本只负责算得快、算得对、算得可审计。

---

## 免责

本仓库为工具教学 / 工程演示，不构成任何投资建议；所涉公司、行情与财报数字为录制时点快照或历史披露，
非实时投资依据；脚本估值假设为示例。决策与风险请自行承担。
