#!/usr/bin/env bash
# 金融分析师 Agent · 一键装环境
# 复用仓库级通用环境安装配置（scripts/setup-env.sh），在本目录建项目级 .venv。
set -euo pipefail

AGENT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$AGENT_DIR/../.." && pwd)"

echo "==> 金融分析师 Agent 环境安装"
AGENT_DIR="$AGENT_DIR" bash "$REPO_ROOT/scripts/setup-env.sh"

cat <<'EOF'

==> 下一步（配 MCP / 权限，见本目录 README.md）：
  1) 接金融数据 MCP（免 token）：
       claude mcp add akshare-one -- uvx akshare-one-mcp
     （或直接用随附的 .mcp.json，Claude Code 打开本目录即识别）
  2) 把财报 PDF 放进 ./data/
  3) 用 Claude Code 打开本目录 —— CLAUDE.md(人设/口径/红线) 与 .claude/(权限+skill) 自动加载
  4) 跑脚本示例：
       ./.venv/bin/python scripts/dcf_valuation.py
       ./.venv/bin/python scripts/comparable_valuation.py
       ./.venv/bin/python scripts/export_excel.py
       ./.venv/bin/python scripts/extract_to_csv.py
EOF
