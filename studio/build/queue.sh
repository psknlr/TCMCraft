#!/bin/sh
# queue.sh <name> <line>...: build steps one after another in the background, each log in /tmp/log-<name>-<n>
n=$1; shift; i=0
(for l in "$@"; do i=$((i+1)); TILES=${TILES:-/tmp/tiles} PRINTS=${PRINTS:-/tmp/prints} ~/w/venv/bin/python "$(dirname "$0")"/$l > /tmp/log-$n-$i 2>&1; echo "$l done $?" >> /tmp/log-$n; done) &
