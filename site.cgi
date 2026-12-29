#!/bin/sh
DATA=/etc/site-data
mkdir -p "$DATA"
USERS="$DATA/users.txt"; COUNT="$DATA/count.txt"; VISITS="$DATA/visits.txt"; SESS="$DATA/sessions.txt"
touch "$USERS" "$VISITS" "$SESS"; [ -f "$COUNT" ] || echo 0 > "$COUNT"
esc() { printf '%s' "$1" | sed 's/&/\&amp;/g;s/</\&lt;/g;s/>/\&gt;/g;s/"/\&quot;/g'; }
field() { printf '%s' "$BODY" | tr '&' '\n' | sed -n "s/^$1=//p" | head -1 | awk 'BEGIN{for(i=0;i<256;i++)h[sprintf("%02X",i)]=i}{s=$0;o="";while(length(s)){c=substr(s,1,1);if(c=="%"&&length(s)>=3){o=o sprintf("%c",h[toupper(substr(s,2,2))]);s=substr(s,4)}else if(c=="+"){o=o" ";s=substr(s,2)}else{o=o c;s=substr(s,2)}}print o}'; }
hashpw() { printf '%s' "$1:$2" | sha256sum | cut -d' ' -f1; }
MSG=""
if [ "$REQUEST_METHOD" = "POST" ]; then
  BODY=$(dd bs=1 count="${CONTENT_LENGTH:-0}" 2>/dev/null)
  ACT=$(field action); USER=$(field user); PASS=$(field pass)
  case "$USER" in *:*|*' '*|*'<'*|*'>'*|*'&'*|'') USER="";; esac
  if [ "$ACT" = "register" ]; then
    if [ ${#USER} -lt 3 ] || [ ${#PASS} -lt 4 ]; then MSG="名前は3文字以上、パスワードは4文字以上";
    elif grep -q "^$USER:" "$USERS"; then MSG="その名前は使用中";
    else echo "$USER:$(hashpw "$USER" "$PASS")" >> "$USERS"; MSG="登録できた。ログインして"; fi
  elif [ "$ACT" = "login" ]; then
    H=$(hashpw "$USER" "$PASS")
    if grep -q "^$USER:$H\$" "$USERS"; then
      TOKEN=$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')
      echo "$TOKEN:$USER" >> "$SESS"
      printf 'Set-Cookie: sess=%s; Path=/; HttpOnly\r\n' "$TOKEN"
      MSG="ログインした: $USER"
    else MSG="名前かパスワードが違う"; fi
  elif [ "$ACT" = "search" ]; then
    Q=$(field q); case "$Q" in *:*|*' '*|'') Q="";; esac
    if [ -n "$Q" ] && grep -q "^$Q:" "$USERS"; then MSG="見つかった: $Q"; else MSG="見つからない"; fi
  fi
else
  case "$HTTP_COOKIE" in *counted=1*) ;; *) printf 'Set-Cookie: counted=1; Path=/; Max-Age=86400\r\n'; N=$(cat "$COUNT"); N=$((N+1)); echo "$N" > "$COUNT";; esac
  date '+%Y-%m-%d %H:%M:%S' >> "$VISITS"
  tail -20 "$VISITS" > "$VISITS.tmp" && mv "$VISITS.tmp" "$VISITS"
fi
N=$(cat "$COUNT")
WHO=""
TOKEN=$(printf '%s' "$HTTP_COOKIE" | sed -n 's/.*sess=\([a-f0-9]*\).*/\1/p')
[ -n "$TOKEN" ] && WHO=$(sed -n "s/^$TOKEN://p" "$SESS" | head -1)
printf 'Content-Type: text/html; charset=utf-8\r\n\r\n'
cat <<EOF
<!doctype html><meta charset=utf-8><title>個人サイト</title>
<style>body{background:#008080;font-family:sans-serif;text-align:center}.win{background:#c0c0c0;border:2px outset #fff;width:520px;max-width:92vw;margin:30px auto;padding:0 0 16px}.bar{background:#000080;color:#fff;text-align:left;padding:4px 8px;font-weight:bold}button,input{border:2px outset #fff;background:#c0c0c0;padding:4px 10px}.count{font-size:42px;background:#000;color:#0f0;display:inline-block;padding:4px 18px;font-family:monospace}</style>
<div class=win><div class=bar>個人サイト - 550円ルーター</div>
<p>訪問者カウンタ</p><div class=count>$N</div>
<p>$(esc "$MSG")</p>
EOF
if [ -n "$WHO" ]; then echo "<p>ログイン中: $(esc "$WHO")</p>"; fi
cat <<'EOF'
<form method=post><input type=hidden name=action value=register>
<input name=user placeholder="アカウント名"> <input name=pass type=password placeholder="パスワード">
<button>新規登録</button></form>
<form method=post><input type=hidden name=action value=login>
<input name=user placeholder="アカウント名"> <input name=pass type=password placeholder="パスワード">
<button>ログイン</button></form>
<form method=post><input type=hidden name=action value=search>
<input name=q placeholder="アカウント名検索"> <button>検索</button></form>
<p><a href="/tetris.html">Z軸テトリス</a> / <a href="/cgi-bin/score">ランキング</a></p>
EOF
echo "<p>最近の訪問</p><pre>"
tail -5 "$VISITS"
echo "</pre></div>"
