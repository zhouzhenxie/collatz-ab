#!/bin/sh
set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -Wall -DBITS=19 -DDEPTH=3 support.cpp -o support_main
g++ -std=c++17 -O3 -Wall -DBITS=18 -DDEPTH=3 support_ref.cpp -o support_cross
./support_main 8 > support_main.log
./support_cross 8 > support_cross.log
cmp support_main.log support_main.txt
cmp support_cross.log support_cross.txt
python3 -B check_short_add.py
