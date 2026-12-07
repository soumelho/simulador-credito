#!/usr/bin/env bash
# Sincroniza o simulador com o GitHub a partir do san-pc.
# Pré-requisito: gh auth login (só na primeira vez).
set -euo pipefail
cd "$(dirname "$0")"

git remote get-url origin >/dev/null 2>&1 \
  || git remote add origin https://github.com/soumelho/simulador-credito.git
git push -u origin main
