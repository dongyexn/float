#!/bin/bash
# 배경음 재료 받기(약 4GB): bash tools/3d/bgm/src/fetch.sh [폴더=/home/claude/mc/src] → 그 뒤 MC_SRC=<폴더> python3 main.py <outdir> (밤: NIGHT=1)
# pip: numpy scipy soundfile librosa pyloudnorm noisereduce. 한 곡 약 25초, 메모리 때문에 한 번에 하나씩.
set -e; H=$(cd "$(dirname "$0")" && pwd); S=${1:-/home/claude/mc/src}; mkdir -p "$S"; cd "$S"
get(){ [ -d $1 ] || git clone -q --filter=blob:none --no-checkout --depth 1 $2 $1; (cd $1; git sparse-checkout init --no-cone; cat > .git/info/sparse-checkout; git checkout -q); }
get vcsl https://github.com/sgossner/VCSL <<'L'
/Chordophones/Zithers/Upright Piano, Knight/
/Chordophones/Composite Chordophones/Concert Harp/
/Idiophones/Struck Idiophones/Vibraphone/Soft Mallets/
/Idiophones/Struck Idiophones/Marimba/
/Idiophones/Struck Idiophones/Hi-Hat Cymbal/
/Idiophones/Struck Idiophones/Shaker, Small/
/Idiophones/Struck Idiophones/Shaker, Large/
/Membranophones/Struck Membranophones/Snare Drum, Modern 1/
L
get vsco https://github.com/sgossner/VSCO-2-CE <<'L'
/Strings/Viola Section/
/Strings/Violin Section/susVib/
/Strings/Cello Section/
/Strings/Solo Contrabass/Pizz/
/Woodwinds/Clarinet/susLong/
/Woodwinds/Flute/susvib/
/Woodwinds/Bassoon/sus/
/Brass/F Horn/sus/
/Brass/Trumpet/
/VSCO 1 Percussion/drums/bass/
L
mkdir -p vsco/Perc; cp "vsco/VSCO 1 Percussion/drums/bass/"bdrum_muted_pp_* vsco/Perc/
get gmsf https://github.com/gleitz/midi-js-soundfonts <<'L'
/FluidR3_GM/acoustic_guitar_nylon-mp3/
/FluidR3_GM/electric_piano_1-mp3/
L
mkdir -p gm; for i in acoustic_guitar_nylon electric_piano_1; do ln -sfn ../gmsf/FluidR3_GM/$i-mp3 gm/$i; done
[ -d harp_dn ] || python3 "$H/harp_denoise.py" "$S/vcsl/Chordophones/Composite Chordophones/Concert Harp" "$S/harp_dn"
