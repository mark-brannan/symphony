#!/bin/sh
# Builds signalk-noaa-weather 1.4.4 with the patches beside this script,
# tests it, and packs it into $1. Installs nothing on a SignalK server.
set -eu

OUT=${1:?usage: build.sh /existing/output/dir}
OUT=$(cd "$OUT" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

git clone -q -c advice.detachedHead=false --depth 1 --branch v1.4.4 \
  https://github.com/sbender9/signalk-noaa-weather.git "$WORK/src"
cd "$WORK/src"
git apply "$HERE"/*.patch
npm install --silent --no-audit --no-fund --ignore-scripts --no-package-lock
# --types: a dependency ships an empty @types/minimatch that plain tsc trips on.
./node_modules/.bin/tsc --types node
PLUGIN_DIR="$WORK/src" node --test "$HERE/test.js"
# npm falls back to .gitignore, which leaves dist out of the package.
echo 'node_modules' >.npmignore
npm pack --silent --pack-destination "$OUT"
