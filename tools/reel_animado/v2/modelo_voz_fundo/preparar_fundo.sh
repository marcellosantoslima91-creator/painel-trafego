#!/bin/bash
# Uso: ./preparar_fundo.sh video_original.mp4 DURACAO_SEGUNDOS saida.mp4
# Corta margens (tira marcas de água), passa a 1080x1920, desfoca, aplica o véu escuro ao centro e repete o vídeo até à duração pedida.
set -e
SRC=$1; DUR=$2; OUT=$3; DIR=$(cd "$(dirname "$0")" && pwd); TMP=$(mktemp -d)
read W H < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$SRC" | tr ',' ' ')
CH=$(python3 -c "print(int($H*0.86)//2*2)"); CW=$(python3 -c "print(int($CH*9/16)//2*2)")
ffmpeg -y -loglevel error -i "$SRC" -loop 1 -i "$DIR/veil.png" -an -filter_complex \
 "[0:v]crop=$CW:$CH:(iw-$CW)/2:(ih-$CH)/2,scale=1080:1920:flags=lanczos,gblur=sigma=30,eq=brightness=0.02:saturation=1.2,fps=30[b];[b][1:v]overlay=shortest=1,format=yuv420p" \
 -c:v libx264 -crf 18 -preset veryfast "$TMP/one.mp4"
L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TMP/one.mp4")
python3 - "$TMP" "$L" "$DUR" "$OUT" <<'P'
import sys,subprocess,math
tmp,L,D,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
n=max(1,math.ceil((D-1)/(L-1))); ins=[]; [ins.extend(["-i",f"{tmp}/one.mp4"]) for _ in range(n)]
if n==1: f=f"[0:v]trim=0:{D},setpts=PTS-STARTPTS[v]"
else:
  f=""; prev="0:v"
  for i in range(1,n):
    lab=f"x{i}"; f+=f"[{prev}][{i}:v]xfade=transition=fade:duration=1:offset={i*(L-1):.3f}[{lab}];"; prev=lab
  f+=f"[{prev}]trim=0:{D},setpts=PTS-STARTPTS,format=yuv420p[v]"
subprocess.run(["ffmpeg","-y","-loglevel","error",*ins,"-filter_complex",f,"-map","[v]","-c:v","libx264","-crf","18","-preset","veryfast",out],check=True)
P
rm -rf "$TMP"; echo "fundo pronto: $OUT"
