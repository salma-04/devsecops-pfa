#!/usr/bin/env bash
# Crée la branche demo/vulnerable avec des failles volontaires. NE JAMAIS fusionner dans main.
set -euo pipefail
cd "$(dirname "$0")/.."
git diff --quiet && git diff --cached --quiet || { echo "Commiter d'abord vos changements"; exit 1; }
git checkout -b demo/vulnerable
python3 demo/vulnerable/inject.py
git add -A
git commit --no-verify -m "demo: failles volontaires"
echo "Pousser avec : git push -u origin demo/vulnerable"
