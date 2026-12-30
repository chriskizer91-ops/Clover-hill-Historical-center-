#!/bin/sh
# sh sheet.sh <folder> <out.jpg> [columns] [width of one]   puts all pictures of a folder on one sheet
n=$(ls "$1"/*.jpg | wc -l); c=${3:-3}; w=${4:-560}; r=$(( (n + c - 1) / c ))
ffmpeg -v error -y -pattern_type glob -i "$1/*.jpg" -vf "scale=$w:-2,tile=${c}x${r}:padding=4" -frames:v 1 -q:v 3 "$2"
