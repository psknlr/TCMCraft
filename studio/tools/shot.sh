#!/bin/sh
cd "$(dirname "$0")/.." && exec xvfb-run -a node --experimental-transform-types --no-warnings tools/shot.ts "$@"
