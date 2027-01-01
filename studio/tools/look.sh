#!/bin/sh
# look.sh <look.ts arguments>: needs sh offscreen/build.sh once, and xvfb-run
cd "$(dirname "$0")/.." && exec xvfb-run -a node --experimental-transform-types --no-warnings tools/look.ts "$@"
