#!/usr/bin/env bash
# 0xBroleez-Agents · 通用环境安装配置
# ------------------------------------------------------------------
# 在「调用方 Agent 目录」里建立项目级 .venv 并装好该 Agent 的依赖。
# 强制项目级隔离：绝不往 conda base / 全局环境装包。
#
# 用法（一般由各 Agent 自己的 setup.sh 调用，也可手动跑）：
#   AGENT_DIR=/abs/path/to/agents/<name> bash scripts/setup-env.sh
# 不传 AGENT_DIR 时默认用当前工作目录。
# ------------------------------------------------------------------
set -euo pipefail

AGENT_DIR="${AGENT_DIR:-$PWD}"
cd "$AGENT_DIR"

echo "==> 目标 Agent 目录：$AGENT_DIR"

# 1) 防呆：如果当前激活的是 conda base，提醒但不往里装
if [ "${CONDA_DEFAULT_ENV:-}" = "base" ]; then
  echo "!! 检测到当前处于 conda base 环境——本脚本只会建项目级 .venv，不会污染 base。"
fi

# 2) 优先用 uv（最快、自带解释器管理）；没有则回退到 python -m venv
if command -v uv >/dev/null 2>&1; then
  echo "==> 使用 uv 建项目级虚拟环境 .venv"
  uv venv .venv
  if [ -f requirements.txt ]; then
    uv pip install --python .venv/bin/python -r requirements.txt
  fi
else
  echo "==> 未检测到 uv，回退到 python -m venv"
  python3 -m venv .venv
  ./.venv/bin/python -m pip install --upgrade pip
  if [ -f requirements.txt ]; then
    ./.venv/bin/python -m pip install -r requirements.txt
  fi
fi

echo ""
echo "==> 完成。激活方式："
echo "    source .venv/bin/activate"
echo "    # 或直接用解释器：./.venv/bin/python scripts/xxx.py"
