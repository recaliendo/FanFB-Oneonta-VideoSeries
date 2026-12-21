#!/bin/sh
set -eu
ep=episodes/2026-W15-regular-season-recap-wildcard-live
dest=exports/Oneonta_E02_Phase1_Test_${1:-v01}
python -m unittest discover -s tests -v
python -m fanfb.render --config "$ep/episode.yaml" --backend local --output "$dest.mp4"
python -m fanfb.qa --manifest "$dest.manifest.json"
ffmpeg -nostdin -v error -i "$dest.mp4" -vf "select='eq(n,22)+eq(n,85)+eq(n,150)+eq(n,198)+eq(n,402)+eq(n,450)',scale=270:480,tile=3x2" -frames:v 1 "$dest.png"
