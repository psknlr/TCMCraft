#!/bin/sh
# run.sh <script> <args...>: one build step in the background, its log in /tmp/log-<name>
n="$1-$2-$(echo "$@" | md5sum | cut -c1-4)"; TILES=${TILES:-/tmp/tiles} PRINTS=${PRINTS:-/tmp/prints} nohup ~/w/venv/bin/python "$(dirname "$0")/$1" $(shift; echo "$@") > /tmp/log-$n 2>&1 &
echo /tmp/log-$n
