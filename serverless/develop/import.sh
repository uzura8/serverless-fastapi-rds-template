#!/usr/bin/env bash

set -euo pipefail
IFS=$'\n\t'

# 対象ファイル一覧（var/ 以下のパス）
files=(
  #"2025045本誌-FIN2.csv"
  "2025045GWあると安心チラシ-FIN.csv"
  "2025045LL-FIN3.csv"
  "2025045SH-FIN.csv"
  "2025045YA-FIN.csv"
  "2025045オーガニック-FIN.csv"
)

# チャンクサイズ
CHUNK_SIZE=100

for filename in "${files[@]}"; do
  filepath="var/${filename}"
  echo ">>> import ${filepath}"
  python -m app.cli.main import planning-catalog-items "${filepath}" --chunk-size=${CHUNK_SIZE}
done

