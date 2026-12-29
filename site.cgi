#!/bin/sh
DATA=/etc/site-data; mkdir -p "$DATA"
COUNT="$DATA/count.txt"; VISITS="$DATA/visits.txt"; touch "$VISITS"; [ -f "$COUNT" ] || echo 0 > "$COUNT"
VID=$(printf '%s' "$HTTP_COOKIE" | sed -n 's/.*vid=\([0-9]*\).*/\1/p')
if [ -z "$VID" ]; then
  N=$(cat "$COUNT"); N=$((N+1)); echo "$N" > "$COUNT"; VID=$N
  printf 'Set-Cookie: vid=%s; Path=/; Max-Age=31536000\r\n' "$VID"
  date '+%Y-%m-%d %H:%M:%S' >> "$VISITS"
  tail -20 "$VISITS" > "$VISITS.tmp" && mv "$VISITS.tmp" "$VISITS"
fi
N=$(cat "$COUNT")
printf 'Content-Type: text/html; charset=utf-8\r\n\r\n'
cat <<EOF
<!doctype html><meta charset=utf-8><title>個人サイト</title>
<style>body{background:#008080;font-family:sans-serif;text-align:center}.win{background:#c0c0c0;border:2px outset #fff;width:520px;max-width:92vw;margin:30px auto;padding:0 0 16px}.bar{background:#000080;color:#fff;text-align:left;padding:4px 8px;font-weight:bold}.count{font-size:42px;background:#000;color:#0f0;display:inline-block;padding:4px 18px;font-family:monospace}</style>
<div class=win><div class=bar>個人サイト - 550円ルーター</div>
<p>訪問者カウンタ</p><div class=count>$N</div>
<p>あなたは ${VID} 番目の訪問者です</p>
<p><a href="/tetris.html">Z軸テトリス</a> / <a href="/cgi-bin/score">ランキング</a></p>
<p>最近の訪問</p><pre>
EOF
tail -5 "$VISITS"
echo "</pre></div>"
