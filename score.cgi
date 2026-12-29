#!/bin/sh
DATA=/etc/site-data; mkdir -p "$DATA"; SCORES="$DATA/scores.txt"; touch "$SCORES"
if [ "$REQUEST_METHOD" = "POST" ]; then
  BODY=$(dd bs=1 count="${CONTENT_LENGTH:-0}" 2>/dev/null)
  SCORE=$(printf '%s' "$BODY" | sed -n 's/.*score=\([0-9]*\).*/\1/p')
  VID=$(printf '%s' "$HTTP_COOKIE" | sed -n 's/.*vid=\([0-9]*\).*/\1/p')
  if [ -n "$VID" ] && [ -n "$SCORE" ]; then
    OLD=$(sed -n "s/^$VID://p" "$SCORES" | head -1); OLD=${OLD:-0}
    if [ "$SCORE" -gt "$OLD" ]; then
      grep -v "^$VID:" "$SCORES" > "$SCORES.tmp"; echo "$VID:$SCORE" >> "$SCORES.tmp"; mv "$SCORES.tmp" "$SCORES"
    fi
  fi
  printf 'Content-Type: text/plain\r\n\r\nok'; exit 0
fi
printf 'Content-Type: text/html; charset=utf-8\r\n\r\n'
echo '<!doctype html><meta charset=utf-8><title>ランキング</title><style>body{background:#008080;font-family:sans-serif;text-align:center}.win{background:#c0c0c0;border:2px outset #fff;width:420px;max-width:92vw;margin:30px auto;padding-bottom:16px}.bar{background:#000080;color:#fff;text-align:left;padding:4px 8px;font-weight:bold}pre{font-size:18px}</style><div class=win><div class=bar>Z軸テトリス ランキング</div><pre>'
sort -t: -k2 -nr "$SCORES" | head -20 | sed 's/^\([0-9]*\):/\1番  /'
echo '</pre><p><a href="/">戻る</a></p></div>'
