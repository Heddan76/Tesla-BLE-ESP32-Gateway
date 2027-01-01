#!/bin/sh
set -eu
src=${1:-upstream}
json=${2:?specify the directory containing cJSON.c and cJSON.h}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cc -c "$json/cJSON.c" -o "$tmp/cjson.o"
c++ -std=c++17 -I"$json" -I"$src/main" tests/ota.cpp "$tmp/cjson.o" -o "$tmp/ota"
"$tmp/ota"
for flag in '' '-DCONFIG_TESLA_ETH_OLIMEX_REV_O=1'; do
    c++ -std=c++17 $flag -I"$src/main" -I"$src/test/ota_http_parser" \
        -c "$src/main/ota_coordinator.cpp" -o "$tmp/coordinator.o"
done
