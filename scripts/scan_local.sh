#!/usr/bin/env bash
# Contrôles exécutables sans Docker (sous-ensemble du pipeline).
# Prérequis : pip install bandit semgrep pip-audit
set -euo pipefail
cd "$(dirname "$0")/.."
out=reports
rm -rf "$out" && mkdir -p "$out"
bandit -q -r app scripts -f json -o "$out/bandit.json" --exit-zero
semgrep scan --quiet --metrics=off --config security/semgrep.yml --json --output "$out/semgrep.json" app
pip-audit -r requirements.txt --require-hashes -f json -o "$out/pip-audit.json" || true
echo '{"mode":"block","block_on":["CRITICAL","HIGH"],"always_block_tools":[],"required_reports":["bandit","semgrep","pip-audit"]}' > "$out/policy-local.json"
python3 scripts/gate.py "$out" --policy "$out/policy-local.json"
