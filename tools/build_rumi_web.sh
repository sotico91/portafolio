#!/usr/bin/env bash
# Builds the live Rumi demo (Expo web export) into public/rumi-app/.
# The app's source lives in https://github.com/sotico91/RumiApp; this only sets
# the /rumi-app base path in a local clone, never in the app's repository.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${RUMI_BUILD_DIR:-$ROOT/.rumi-build}"

if [ -d "$WORK/.git" ]; then
  git -C "$WORK" fetch --depth 1 origin && git -C "$WORK" reset --hard origin/HEAD
else
  git clone --depth 1 https://github.com/sotico91/RumiApp.git "$WORK"
fi

cd "$WORK"
npm ci --no-audit --no-fund --loglevel=error
node -e "
const fs = require('fs');
const cfg = JSON.parse(fs.readFileSync('app.json', 'utf8'));
cfg.expo.experiments = { ...(cfg.expo.experiments || {}), baseUrl: '/rumi-app' };
fs.writeFileSync('app.json', JSON.stringify(cfg, null, 2));
"
rm -rf dist-web
CI=1 npx expo export --platform web --output-dir dist-web

rm -rf "$ROOT/public/rumi-app"
cp -r dist-web "$ROOT/public/rumi-app"
echo "Rumi web demo -> public/rumi-app"
