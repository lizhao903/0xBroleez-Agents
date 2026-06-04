#!/usr/bin/env bash
# 重新下载招商银行 600036 视频引用的财报原文，并校验 sha256。
# 文件本体不入库（见仓库 .gitignore），靠本脚本一键复现。
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

dl() {  # dl <url> <outfile>
  echo "==> 下载 $2"
  curl -fL --retry 3 --max-time 180 -o "$2" "$1"
}

dl "https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0325/2025032501329_c.pdf" "招商银行-2024年度报告全文.pdf"
dl "http://static.cninfo.com.cn/finalpage/2025-03-26/1222895153.PDF"               "招商银行-2024年报摘要-巨潮.pdf"
dl "https://pdf.dfcfw.com/pdf/H3_AP202503261647660422_1.pdf"                        "招商银行-2024-净息差等指标-东方财富.pdf"

echo "==> 校验 sha256"
shasum -a 256 -c CHECKSUMS.txt
echo "==> 完成。"
