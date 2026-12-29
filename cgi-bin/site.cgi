#!/bin/sh
DATA=/etc/site-data; mkdir -p "$DATA"
COUNT="$DATA/count.txt"; USERS="$DATA/users.txt"; SESS="$DATA/sessions.txt"; SCORES="$DATA/scores.txt"
touch "$USERS" "$SESS" "$SCORES"; [ -f "$COUNT" ] || echo 0 > "$COUNT"
field() { printf '%s' "$BODY" | tr '&' '\n' | sed -n "s/^$1=//p" | head -1; }
hashpw() { printf '%s' "$1:$2" | sha256sum | cut -d' ' -f1; }
VID=$(printf '%s' "$HTTP_COOKIE" | sed -n 's/.*vid=\([0-9]*\).*/\1/p')
MSG=""
if [ "$REQUEST_METHOD" = "POST" ]; then
  BODY=$(dd bs=1 count="${CONTENT_LENGTH:-0}" 2>/dev/null)
  ACT=$(field action); PASS=$(field pass); Q=$(field q)
  if [ "$ACT" = "register" ] && [ -n "$VID" ]; then
    if [ ${#PASS} -lt 4 ]; then MSG="パスワードは4文字以上";
    elif grep -q "^$VID:" "$USERS"; then MSG="登録済み";
    else echo "$VID:$(hashpw "$VID" "$PASS")" >> "$USERS"; MSG="登録できた"; fi
  elif [ "$ACT" = "login" ]; then
    NUM=$(field num); H=$(hashpw "$NUM" "$PASS")
    if grep -q "^$NUM:$H\$" "$USERS"; then
      TOKEN=$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')
      echo "$TOKEN:$NUM" >> "$SESS"
      printf 'Set-Cookie: sess=%s; Path=/; HttpOnly\r\n' "$TOKEN"
      printf 'Set-Cookie: vid=%s; Path=/; Max-Age=31536000\r\n' "$NUM"
      VID=$NUM; MSG="ログインした"
    else MSG="番号かパスワードが違う"; fi
  elif [ "$ACT" = "search" ]; then
    S=$(sed -n "s/^$Q://p" "$SCORES" | head -1)
    if [ -n "$S" ]; then MSG="${Q}番の最高スコア: $S"; else MSG="${Q}番の記録なし"; fi
  fi
fi
CUR=$(cat "$COUNT"); case "$VID" in ''|*[!0-9]*) VID="";; *) [ "$VID" -gt "$CUR" ] && VID="";; esac
if [ -z "$VID" ]; then
  N=$(cat "$COUNT"); N=$((N+1)); echo "$N" > "$COUNT"; VID=$N
  printf 'Set-Cookie: vid=%s; Path=/; Max-Age=31536000\r\n' "$VID"
fi
N=$(cat "$COUNT")
TOKEN=$(printf '%s' "$HTTP_COOKIE" | sed -n 's/.*sess=\([a-f0-9]*\).*/\1/p')
WHO=""; [ -n "$TOKEN" ] && WHO=$(sed -n "s/^$TOKEN://p" "$SESS" | head -1)
[ "$MSG" = "ログインした" ] && WHO=$VID
printf 'Content-Type: text/html; charset=utf-8\r\n\r\n'
cat <<EOF
<!doctype html><meta charset=utf-8><title>個人サイト</title>
<style>
body{background:#008080;font-family:sans-serif;text-align:center}
.win{background:#c0c0c0;border:2px outset #fff;width:520px;max-width:94vw;margin:30px auto;padding-bottom:16px}
.bar{background:#000080;color:#fff;text-align:left;padding:4px 8px;font-weight:bold;display:flex;justify-content:space-between}
.count{font-size:42px;background:#000;color:#0f0;display:inline-block;padding:4px 18px;font-family:monospace}
button,input{border:2px outset #fff;background:#c0c0c0;padding:5px 12px;font:inherit}
.modal{display:none}
.modal .win{position:fixed;left:50%;top:12vh;transform:translateX(-50%);width:520px;height:auto;min-width:280px;min-height:160px;overflow:hidden}.grip{position:absolute;right:0;bottom:0;width:18px;height:18px;cursor:nwse-resize;background:linear-gradient(135deg,transparent 50%,#888 50%)}
.modal iframe{width:100%;height:calc(100% - 30px);border:0;background:#fff}
.x{padding:0 7px}
pre{font-size:17px}
</style>
<div class=win><div class=bar><span>個人サイト - 550円ルーター</span></div>
<p>訪問者カウンタ</p><div class=count>$N</div>
<p>あなたは ${VID} 番目の訪問者です</p>
EOF
[ -n "$WHO" ] && echo "<p>ログイン中: ${WHO}番</p>"
[ -n "$MSG" ] && echo "<p>$MSG</p>"
cat <<EOF
<p><button onclick="show('auth')">新規登録/ログイン</button></p>
<p><button onclick="show('games')">ゲーム</button> <button onclick="show('rank')">ランキング</button></p>
</div>

<div class=modal id=auth><div class=win><div class=bar><span>新規登録/ログイン</span><span><button class=x onclick="minWin(this)">_</button><button class=x onclick="maxWin(this)">□</button><button class=x onclick="hide('auth')">×</button></span></div>
<p><button onclick="hide('auth');show('reg')">新規登録</button> <button onclick="hide('auth');show('login')">ログイン</button></p></div></div>

<div class=modal id=reg><div class=win><div class=bar><span>新規登録</span><span><button class=x onclick="minWin(this)">_</button><button class=x onclick="maxWin(this)">□</button><button class=x onclick="hide('reg')">×</button></span></div>
<p>あなたは ${VID} 番目の訪問者です</p>
<form method=post><input type=hidden name=action value=register>
<p><input name=pass type=password placeholder="パスワード"></p>
<button>決定</button></form></div></div>

<div class=modal id=login><div class=win><div class=bar><span>ログイン</span><span><button class=x onclick="minWin(this)">_</button><button class=x onclick="maxWin(this)">□</button><button class=x onclick="hide('login')">×</button></span></div>
<form method=post><input type=hidden name=action value=login>
<p>あなたは何人目の訪問者？ <input name=num size=6></p>
<p><input name=pass type=password placeholder="パスワード"></p>
<button>ログイン</button></form></div></div>

<div class=modal id=games><div class=win><div class=bar><span>ゲーム</span><span><button class=x onclick="minWin(this)">_</button><button class=x onclick="maxWin(this)">□</button><button class=x onclick="hide('games')">×</button></span></div>
<p><button onclick="play()">Z軸テトリス</button></p></div></div>

<div class=modal id=game><div class=win style="width:96vw"><div class=bar><span>Z軸テトリス</span><span><button class=x onclick="minWin(this)">_</button><button class=x onclick="maxWin(this)">□</button><button class=x onclick="hide('game')">×</button></span></div>
<iframe id=frame></iframe></div></div>

<div class=modal id=rank><div class=win><div class=bar><span>ランキング</span><span><button class=x onclick="minWin(this)">_</button><button class=x onclick="maxWin(this)">□</button><button class=x onclick="hide('rank')">×</button></span></div>
<form method=post><input type=hidden name=action value=search>
<input name=q size=6 placeholder="番号" required pattern="[0-9]+"> <button>ユーザー検索</button></form>
<pre>
EOF
sort -t: -k2 -nr "$SCORES" | head -20 | sed 's/^\([0-9]*\):/\1番  /'
cat <<'EOF'
</pre></div></div>
<script>
function show(id){document.getElementById(id).style.display='block'}
function hide(id){document.getElementById(id).style.display='none';if(id=='game')document.getElementById('frame').src='about:blank'}
function maxWin(b){const w=b.closest('.win');if(w.dataset.max){w.style.cssText=w.dataset.old;delete w.dataset.max}else{w.dataset.old=w.style.cssText;w.dataset.max=1;w.style.position='fixed';w.style.left='0';w.style.top='0';w.style.width='100vw';w.style.height='100vh';w.style.margin='0';w.style.maxWidth='none'}}
function minWin(b){const m=b.closest('.modal');m.style.display='none';const t=document.createElement('button');t.textContent=m.querySelector('.bar span').textContent;t.onclick=()=>{m.style.display='block';t.remove()};document.getElementById('taskbar').appendChild(t)}
function play(){hide('games');show('game');document.getElementById('frame').src='/games/tetris.html'}
document.querySelectorAll('.modal .win').forEach(w=>{
 const g=document.createElement('div');g.className='grip';w.appendChild(g);
 let rz=false,sx,sy,sw,sh;
 g.addEventListener('mousedown',e=>{rz=true;sx=e.clientX;sy=e.clientY;const r=w.getBoundingClientRect();sw=r.width;sh=r.height;w.style.transform='none';w.style.left=r.left+'px';w.style.top=r.top+'px';e.preventDefault()});
 document.addEventListener('mousemove',e=>{if(rz){w.style.width=Math.max(280,sw+e.clientX-sx)+'px';w.style.height=Math.max(160,sh+e.clientY-sy)+'px'}});
 document.addEventListener('mouseup',()=>rz=false);
 const bar=w.querySelector('.bar');let dx,dy,drag=false;
 bar.addEventListener('mousedown',e=>{if(e.target.tagName=='BUTTON')return;drag=true;const r=w.getBoundingClientRect();dx=e.clientX-r.left;dy=e.clientY-r.top;w.style.transform='none';w.style.margin='0';w.style.left=r.left+'px';w.style.top=r.top+'px'});
 document.addEventListener('mousemove',e=>{if(drag){w.style.left=(e.clientX-dx)+'px';w.style.top=(e.clientY-dy)+'px'}});
 document.addEventListener('mouseup',()=>drag=false);
});
</script><div id=taskbar style="position:fixed;left:0;right:0;bottom:0;background:#c0c0c0;border-top:2px outset #fff;padding:4px;text-align:left"></div>
EOF
