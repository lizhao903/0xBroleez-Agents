# 0xBroleez-Agents

> 个人 **Agent 仓库**。集中管理与版本化我做视频 / 实战时搭出来的可复现 Agent：
> 每个 Agent 是一个独立文件夹，自带它的全部配置说明、MCP / 权限、用到的 skill 与脚本，
> clone 下来按 `setup.sh` 装好环境即可复跑。
>
> 与 [`0xBroleez-SKILLS`](https://github.com/lizhao903/0xBroleez-SKILLS) 的分工：
> **SKILLS 仓库**收录可跨项目复用的通用 skill；**本仓库**收录「一个完整 Agent 的现场」——
> 含人设、口径、红线、专属脚本，以及**只服务于这个 Agent、不进 SKILLS 库**的随附 skill。

## 当前 Agent 清单

| Agent | 描述 | 配套视频系列 | 状态 |
|---|---|---|---|
| [claude-code-financial-analyst](agents/claude-code-financial-analyst/) | 用 Claude Code 搭一个「金融分析师」Agent：接 `akshare-one` MCP 拉真行情/财报，啃财报 PDF → 三张表，写可复算 DCF / 可比公司估值，多源去幻觉研究，出一页纸投研 memo，全程可追溯。含 `CLAUDE.md` 人设口径、MCP/权限配置、2 个随附 skill、4 个 Python 脚本 | [系列·用 Claude Code 做一个金融分析师](https://github.com/lizhao903)（E1–E8） | active |

> 新增 Agent 需要更新这张表。

## 仓库结构

```
0xBroleez-Agents/
├── README.md                 # 本文件：Agent 清单
├── scripts/
│   └── setup-env.sh          # 通用环境安装配置（uv 建项目级 .venv，禁用 conda base）
└── agents/
    └── <agent-name>/         # 一个独立 Agent 的全部现场
        ├── README.md         # 该 Agent 的完整配置说明 + 复现步骤
        ├── CLAUDE.md         # Agent 人设 / 数据口径 / 合规红线
        ├── .mcp.json         # 接的 MCP
        ├── .claude/          # 权限 settings + 随附 skill（不进 SKILLS 库）
        ├── scripts/          # 该 Agent 用到的脚本
        ├── requirements.txt  # Python 依赖
        └── setup.sh          # 一键装环境（调用仓库级 scripts/setup-env.sh）
```

## 快速开始

```bash
git clone <this-repo>
cd 0xBroleez-Agents/agents/claude-code-financial-analyst
./setup.sh            # 建项目级 .venv 并装依赖（不碰 conda base）
# 然后按该 Agent 的 README.md 配 MCP / 权限，用 Claude Code 打开此目录即可
```

## 环境隔离约定（强制）

所有 Agent 的 Python 依赖一律装进**项目级 `.venv`**（由 `scripts/setup-env.sh` 用 `uv` 建立），
**禁止**装进 conda `base` 或全局环境。详见 [scripts/setup-env.sh](scripts/setup-env.sh)。

## 许可与免责

仓库内所有金融相关 Agent 均为**工具教学 / 工程演示**，不构成任何投资建议；
演示所用公司、行情与财报数字为录制时点快照或历史披露，非实时投资依据。
