#!/bin/sh
# Compiles gl.c (needs gcc and Mesa's libGL, nothing from a package index).
set -e; out=${SC_GL:-/tmp/sc-gl/gl.node}; mkdir -p "$(dirname "$out")"
gcc -shared -fPIC -O2 -I"$(dirname "$(dirname "$(readlink -f "$(command -v node)")")")/include/node" -o "$out" "$(dirname "$0")/gl.c" -ldl
