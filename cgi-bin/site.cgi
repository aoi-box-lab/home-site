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
*{box-sizing:border-box}
body{background:#008080;font-family:"MS Sans Serif",Tahoma,sans-serif;text-align:center;margin:0;padding-bottom:34px;font-size:14px}
.win{background:#c0c0c0;width:460px;max-width:94vw;margin:18px auto;padding:2px;
 box-shadow:inset -1px -1px #0a0a0a,inset 1px 1px #dfdfdf,inset -2px -2px #808080,inset 2px 2px #fff}
.bar{touch-action:none;background:#000080;color:#fff;text-align:left;height:20px;padding:2px 2px 2px 4px;font-weight:bold;font-size:13px;
 display:flex;align-items:center;justify-content:space-between;user-select:none;cursor:default}
.bar .title{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:16px}
.bar .btns{display:flex;align-items:center;flex:none}
.bar button.x{width:16px;height:14px;padding:0;margin:0;font-size:10px;line-height:1;color:#000;background:#c0c0c0;
 border:0;box-shadow:inset -1px -1px #0a0a0a,inset 1px 1px #fff,inset -2px -2px #808080,inset 2px 2px #dfdfdf;
 display:flex;align-items:center;justify-content:center;cursor:pointer}
.bar button.x i{display:block;width:8px;height:7px;border:1px solid #000;border-top:2px solid #000}.bar button.x i.min{height:2px;border:0;background:#000;margin-top:5px}.bar button.x:active{box-shadow:inset -1px -1px #fff,inset 1px 1px #0a0a0a,inset -2px -2px #dfdfdf,inset 2px 2px #808080}
.bar button.x.close{margin-left:2px}
.count{font-size:42px;background:#000;color:#0f0;display:inline-block;padding:4px 18px;font-family:monospace}
button{min-width:96px;height:26px}button,input{border:0;background:#c0c0c0;padding:4px 12px;font:inherit;color:#000;
 box-shadow:inset -1px -1px #0a0a0a,inset 1px 1px #fff,inset -2px -2px #808080,inset 2px 2px #dfdfdf}
button:active{box-shadow:inset -1px -1px #fff,inset 1px 1px #0a0a0a,inset -2px -2px #dfdfdf,inset 2px 2px #808080}
input{background:#fff;box-shadow:inset -1px -1px #fff,inset 1px 1px #808080,inset -2px -2px #dfdfdf,inset 2px 2px #0a0a0a}
.modal{display:none}
.modal .win{position:fixed;left:50%;top:10vh;transform:translateX(-50%);width:520px;max-width:96vw;height:auto;
 min-width:280px;min-height:140px;margin:0;display:flex;flex-direction:column;overflow:hidden;text-align:center}
#game .win{width:min(960px,96vw);height:82vh}
.modal iframe{flex:1;width:100%;min-height:0;border:0;background:#fff}
.griposition:absolute;right:1px;bottom:1px;width:14px;height:14px;cursor:nwse-resize;z-index:5;touch-action:none;background:repeating-linear-gradient(135deg,transparent 0 3px,#808080 3px 4px,#fff 4px 5px)}
.win.inactive .bar{touch-action:none;background:#808080}
#taskbar{position:fixed;left:0;right:0;bottom:0;height:30px;background:#c0c0c0;
 box-shadow:inset 0 1px #dfdfdf,inset 0 2px #fff;padding:3px;text-align:left;display:flex;gap:4px;z-index:9999}
#taskbar button{padding:2px 10px;font-size:13px}
pre{font-size:15px;margin:8px}p{margin:8px}
</style>
<div class=win><div class=bar><span class=title>個人サイト - 550円ルーター</span></div>
<p>訪問者カウンタ</p><div class=count>$N</div>
<p>あなたは ${VID} 番目の訪問者です</p>
EOF
[ -n "$WHO" ] && echo "<p>ログイン中: ${WHO}番</p>"
[ -n "$MSG" ] && echo "<p>$MSG</p>"
cat <<EOF
<p><button onclick="show('auth')">新規登録/ログイン</button></p>
<p><button onclick="show('games')">ゲーム</button> <button onclick="show('rank')">ランキング</button></p>
</div>

<div class=modal id=auth><div class=win><div class=bar><span class=title>新規登録/ログイン</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('auth')">×</button></span></div>
<p><button onclick="hide('auth');show('reg')">新規登録</button> <button onclick="hide('auth');show('login')">ログイン</button></p></div></div>

<div class=modal id=reg><div class=win><div class=bar><span class=title>新規登録</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('reg')">×</button></span></div>
<p>あなたは ${VID} 番目の訪問者です</p>
<form method=post><input type=hidden name=action value=register>
<p><input name=pass type=password placeholder="パスワード"></p>
<button>決定</button></form></div></div>

<div class=modal id=login><div class=win><div class=bar><span class=title>ログイン</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('login')">×</button></span></div>
<form method=post><input type=hidden name=action value=login>
<p>あなたは何人目の訪問者？ <input name=num size=6></p>
<p><input name=pass type=password placeholder="パスワード"></p>
<button>ログイン</button></form></div></div>

<div class=modal id=games><div class=win><div class=bar><span class=title>ゲーム</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('games')">×</button></span></div>
<p><button onclick="play()">Z軸テトリス</button></p></div></div>

<div class=modal id=game><div class=win><div class=bar><span class=title>Z軸テトリス</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('game')">×</button></span></div>
<iframe id=frame></iframe></div></div>

<div class=modal id=rank><div class=win><div class=bar><span class=title>ランキング</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('rank')">×</button></span></div>
<form method=post><input type=hidden name=action value=search>
<input name=q size=6 placeholder="番号" required pattern="[0-9]+"> <button>ユーザー検索</button></form>
<pre>
EOF
sort -t: -k2 -nr "$SCORES" | head -20 | sed 's/^\([0-9]*\):/\1番  /'
cat <<'EOF'
</pre></div></div>
<script>
let zTop=10;
function front(w){document.querySelectorAll('.modal .win').forEach(x=>x.classList.add('inactive'));w.classList.remove('inactive');w.style.zIndex=++zTop}
function show(id){const m=document.getElementById(id),w=m.querySelector('.win');if(m.style.display!='block'&&!w.dataset.placed){const n=document.querySelectorAll('.modal[style*="block"]').length;w.style.top='calc(10vh + '+(n*24)+'px)';w.dataset.placed=1}m.style.display='block';front(w)}
function hide(id){document.getElementById(id).style.display='none';if(id=='game')document.getElementById('frame').src='about:blank';
 const t=document.querySelector('#taskbar [data-win="'+id+'"]');if(t)t.remove()}
function rect(w){const r=w.getBoundingClientRect();w.style.transform='none';w.style.margin='0';w.style.left=r.left+'px';w.style.top=r.top+'px';w.style.width=r.width+'px';w.style.height=r.height+'px';return r}
function maxWin(b){const w=b.closest('.win');
 if(w.dataset.max){const o=JSON.parse(w.dataset.old);w.style.left=o.l+'px';w.style.top=o.t+'px';w.style.width=o.w+'px';w.style.height=o.h+'px';delete w.dataset.max;w.style.maxWidth='96vw';b.innerHTML='<i></i>'}
 else{const r=rect(w);w.dataset.old=JSON.stringify({l:r.left,t:r.top,w:r.width,h:r.height});w.dataset.max=1;
  w.style.left='0';w.style.top='0';w.style.width='100vw';w.style.height='calc(100vh - 30px)';w.style.maxWidth='none';b.innerHTML='<i></i>'}
 front(w)}
function minWin(b){const m=b.closest('.modal'),id=m.id;m.style.display='none';
 if(document.querySelector('#taskbar [data-win="'+id+'"]'))return;
 const t=document.createElement('button');t.dataset.win=id;t.textContent=m.querySelector('.bar .title').textContent;
 t.onclick=()=>{m.style.display='block';front(m.querySelector('.win'));t.remove()};
 document.getElementById('taskbar').appendChild(t)}
function play(){hide('games');show('game');document.getElementById('frame').src='/games/tetris.html'}
document.querySelectorAll('.modal .win').forEach(w=>{
 const g=document.createElement('div');g.className='grip';w.appendChild(g);
 w.addEventListener('pointerdown',()=>front(w));
 function drag(e,mode){if(e.target.closest('button'))return;if(w.dataset.max)return;
  const r=rect(w),sx=e.clientX,sy=e.clientY;front(w);
  const fr=w.querySelector('iframe');if(fr)fr.style.pointerEvents='none';
  function mv(ev){if(mode=='move'){w.style.left=Math.min(Math.max(ev.clientX-(sx-r.left),-r.width+80),innerWidth-60)+'px';
    w.style.top=Math.min(Math.max(ev.clientY-(sy-r.top),0),innerHeight-60)+'px'}
   else{w.style.width=Math.max(280,r.width+ev.clientX-sx)+'px';w.style.height=Math.max(140,r.height+ev.clientY-sy)+'px'}}
  function up(){document.removeEventListener('pointermove',mv);document.removeEventListener('pointerup',up);if(fr)fr.style.pointerEvents=''}
  document.addEventListener('pointermove',mv);document.addEventListener('pointerup',up);e.preventDefault()}
 w.querySelector('.bar').addEventListener('pointerdown',e=>drag(e,'move'));
 w.querySelector('.bar').addEventListener('dblclick',e=>{if(!e.target.closest('button'))maxWin(w.querySelectorAll('.bar button')[1])});
 g.addEventListener('pointerdown',e=>drag(e,'size'));
});
</script><div id=taskbar><button><b>スタート</b></button></div>
EOF
