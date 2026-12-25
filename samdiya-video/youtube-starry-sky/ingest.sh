# link new clips, one combined sheet per clip: 12 frames on top, sound picture below
cd /tmp/claude-0/s/615240746291/scratchpad/wardrobe; N=""
while read f; do n=$(basename "$f" | grep -oE 'IMG_[0-9]+\.MOV'); [ -e raw/$n ] || { ln -s "$f" raw/$n; N="$N ${n:4:4}"; }; done < <(find /mnt/user-data/uploads /root/.claude/uploads -type f -iname '*.mov')
one(){ i=$1; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 raw/IMG_$i.MOV); echo "$i $d $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,avg_frame_rate -of csv=p=0 raw/IMG_$i.MOV)"
for k in 0 1 2 3 4 5 6 7 8 9 10 11; do t=$(python3 -c "print(round($d*($k+.3)/12,2))"); ffmpeg -v error -y -threads 1 -ss $t -i raw/IMG_$i.MOV -frames:v 1 -vf "scale=480:-2,drawtext=text='$i  $t':fontcolor=yellow:fontsize=22:x=6:y=6:box=1:boxcolor=black" v/${i}_$(printf %02d $k).png; done
ffmpeg -v error -y -i raw/IMG_$i.MOV -map 0:a:0 -ac 1 -ar 16000 t/$i.wav; ffmpeg -v error -y -i t/$i.wav -lavfi "showspectrumpic=s=1920x110:legend=0:scale=log:stop=5000" t/s$i.png
ffmpeg -v error -y -i v/${i}_%02d.png -i t/s$i.png -filter_complex "[0]tile=4x3[a];[a][1]vstack" -frames:v 1 v/$i.jpg; rm v/${i}_*.png; }
export -f one; echo $N | tr ' ' '\n' | sort | xargs -P 4 -I{} bash -c 'one {}' | sort
