#!/usr/bin/env bash
# usage: scripts/rename.sh "New Name"   (renames the product in docs and .env.example; code reads APP_NAME from env)
set -euo pipefail
NEW="${1:?new name}"
OLD=$(grep '^APP_NAME=' .env.example | cut -d= -f2-)
grep -rl "$OLD" --include='*.md' . | xargs -r sed -i "s/${OLD}/${NEW}/g"
sed -i "s/^APP_NAME=.*/APP_NAME=${NEW}/" .env.example
if [ -f .env ]; then grep -q '^APP_NAME=' .env && sed -i "s/^APP_NAME=.*/APP_NAME=${NEW}/" .env || echo "APP_NAME=${NEW}" >> .env; fi
echo "Renamed ${OLD} -> ${NEW}"
