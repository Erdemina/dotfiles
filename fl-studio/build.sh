#!/usr/bin/env bash
# Builds a patched copy of the Bottles runner proton-cachyos-11.0-20260703-slr-x86_64_v3 in which OpenGL/Direct3D
# plugin windows (Vital, Serum 2...) stay visible while they are dragged inside FL Studio.
# Only win32u.so changes. The patch belongs to this exact Wine commit; another runner version needs its own commit.
#   ./build.sh   then pick the runner "proton-cachyos-11.0-20260703-flfix" in Bottles
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
commit=b5f2dc7b5906ef864f83df8fef94c9f539eaad2d
runners=$HOME/.var/app/com.usebottles.bottles/data/bottles/runners
from=$runners/proton-cachyos-11.0-20260703-slr-x86_64_v3
to=$runners/proton-cachyos-11.0-20260703-flfix
work=${XDG_CACHE_HOME:-$HOME/.cache}/wine-fl-build
[ -d "$from" ] || { echo "Runner not installed: $from" >&2; exit 1; }

rm -rf "$work"; mkdir -p "$work/src" "$work/b"; cd "$work/src"
git init -q
git fetch -q --depth 1 https://github.com/CachyOS/wine-cachyos.git "$commit"
git checkout -q FETCH_HEAD
git apply "$here/win32u-present-moved-plugins.patch"
XDG_CACHE_HOME=$work/c dlls/winevulkan/make_vulkan -x vk.xml -X video.xml
tools/make_requests; tools/make_specfiles; autoreconf -f
cd ../b
x86_64_CC=clang ../src/configure --enable-win64 --enable-archs=x86_64 --disable-tests CFLAGS="-O2 -march=x86-64-v3 -g0"
make -j"$(nproc)" dlls/win32u/win32u.so

[ -d "$to" ] || cp -a --reflink=auto "$from" "$to"
strip -o "$to/files/lib/wine/x86_64-unix/win32u.so" dlls/win32u/win32u.so
rm -rf "$work"
echo "Ready: $to"
