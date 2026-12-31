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
    case "$Q" in ''|*[!0-9]*) MSG="" ;;
    *) S=$(sed -n "s/^$Q://p" "$SCORES" | head -1)
       if [ -n "$S" ]; then MSG="${Q}番の最高スコア: $S"; else MSG="${Q}番の記録なし"; fi ;;
    esac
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
<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>青い箱の研究室の550円サーバー</title>
<link href="https://fonts.googleapis.com/css2?family=DotGothic16&family=VT323&display=swap" rel=stylesheet>
<style>
*{box-sizing:border-box}
body{background:#008080;font-family:"DotGothic16","MS Sans Serif",sans-serif;text-align:center;margin:0;padding-bottom:34px;font-size:14px}
.win{background:#c3c3c3;width:460px;max-width:94vw;margin:18px auto;padding:3px;
 box-shadow:inset -1px -1px #0a0a0a,inset 1px 1px #dfdfdf,inset -2px -2px #808080,inset 2px 2px #fff}
.bar{touch-action:none;background:#000080;color:#fff;text-align:left;height:18px;padding:1px 2px 1px 3px;font-weight:bold;font-size:12px;
 display:flex;align-items:center;justify-content:space-between;user-select:none;cursor:default}
.bar .title{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:16px}
.bar .btns{display:flex;align-items:center;flex:none}
.bar button.x{width:16px;min-width:16px;height:14px;padding:0;margin:0;font-size:11px;font-weight:bold;line-height:1;color:#000;background:#c3c3c3;
 border:0;box-shadow:inset -1px -1px #0a0a0a,inset 1px 1px #fff,inset -2px -2px #808080,inset 2px 2px #dfdfdf;
 display:flex;align-items:center;justify-content:center;cursor:pointer}
.bar button.x i{display:block;width:8px;height:7px;border:1px solid #000;border-top:2px solid #000}.bar button.x i.res{width:6px;height:5px;box-shadow:2px -2px 0 -1px #c3c3c3,2px -2px 0 0 #000}.bar button.x i.min{height:2px;border:0;background:#000;margin-top:5px}.bar button.x:active{box-shadow:inset -1px -1px #fff,inset 1px 1px #0a0a0a,inset -2px -2px #dfdfdf,inset 2px 2px #808080}
.bar button.x.close{margin-left:2px}.bar button.x i.cls{position:relative;width:8px;height:8px;border:0;background:none}.bar button.x i.cls:before,.bar button.x i.cls:after{content:'';position:absolute;left:0;top:3.5px;width:8px;height:1px;background:#000}.bar button.x i.cls:before{transform:rotate(45deg)}.bar button.x i.cls:after{transform:rotate(-45deg)}
.count{align-self:center;font-size:32px;line-height:1.15;background:#000;color:#0f0;display:inline-block;padding:2px 8px 2px 10px;font-family:monospace;letter-spacing:2px}
button{min-width:88px;height:23px;line-height:1}input{height:23px;vertical-align:top}button,input{border:0;background:#c3c3c3;padding:3px 12px;font:inherit;color:#000;
 box-shadow:inset -1px -1px #0a0a0a,inset 1px 1px #fff,inset -2px -2px #808080,inset 2px 2px #dfdfdf}
button:focus-visible{outline:1px dotted #000;outline-offset:-4px}button:active{box-shadow:inset -1px -1px #fff,inset 1px 1px #0a0a0a,inset -2px -2px #dfdfdf,inset 2px 2px #808080}
input{background:#fff;box-shadow:inset -1px -1px #fff,inset 1px 1px #808080,inset -2px -2px #dfdfdf,inset 2px 2px #0a0a0a}
.modal{display:none}
.modal .win{position:fixed;left:50%;top:16vh;transform:translateX(-50%);width:min(340px,94vw);max-width:96vw;height:auto;
 min-width:260px;min-height:0;margin:0;padding-bottom:14px;display:flex;flex-direction:column;overflow:hidden;text-align:center}
#game .win{width:min(960px,96vw);height:82vh;padding-bottom:3px}
.modal iframe{flex:1;width:100%;min-height:0;border:0;background:#fff}
.grip{position:absolute;right:1px;bottom:1px;width:14px;height:14px;cursor:nwse-resize;z-index:5;touch-action:none;background:repeating-linear-gradient(135deg,transparent 0 3px,#808080 3px 4px,#fff 4px 5px)}
.win.inactive .bar{background:#7b7b7b;color:#c3c3c3}
.win.maxed{box-shadow:none;padding:0}
#taskbar button.on{box-shadow:inset -1px -1px #fff,inset 1px 1px #0a0a0a,inset -2px -2px #dfdfdf,inset 2px 2px #808080;background:#e4e4e4;font-weight:bold}
#taskbar{position:fixed;left:0;right:0;bottom:0;height:28px;background:#c3c3c3;
 box-shadow:inset 0 1px #dfdfdf,inset 0 2px #fff;padding:3px;text-align:left;display:flex;gap:4px;z-index:9999}
#taskbar #startbtn,#taskbar #clock{flex:none}#startbtn{font-weight:bold}#clock{box-shadow:inset -1px -1px #fff,inset 1px 1px #808080;padding:3px 10px}#taskbar button[data-win]{flex:0 1 160px;width:160px}#taskbar button{flex:0 1 auto;min-width:0;padding:1px 10px;font-size:13px;height:22px;min-width:0;max-width:220px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-align:left}
#startmenu button:hover{background:#000080;color:#fff}form{margin:10px 8px 4px}pre{font-family:monospace;font-size:15px;margin:8px 16px;text-align:left;background:#fff;padding:6px 10px;box-shadow:inset -1px -1px #fff,inset 1px 1px #808080,inset -2px -2px #dfdfdf,inset 2px 2px #0a0a0a}p{margin:8px}

.modebtn.on{box-shadow:inset -1px -1px #fff,inset 1px 1px #0a0a0a,inset -2px -2px #dfdfdf,inset 2px 2px #808080;background:#e4e4e4;font-weight:bold}
body.mobile{font-size:16px}
body.mobile .modal .win{left:2vw!important;top:6px!important;width:96vw!important;max-width:96vw!important;min-width:0!important;transform:none!important;max-height:calc(100dvh - 42px);overflow:auto}
body.mobile #game .win{height:calc(100dvh - 42px)!important}
body.mobile button{min-width:124px;height:42px}
body.mobile input{height:42px;font-size:16px}
body.mobile .bar{height:30px;font-size:15px}
body.mobile .bar button.x{width:30px;min-width:30px;height:24px}
body.mobile .grip{display:none}
body.mobile #taskbar button[data-win]{display:none}
body.mobile #startmenu{width:min(280px,94vw)}
body.mobile #startmenu button{height:42px}
#icons{position:fixed;left:8px;top:8px;display:flex;flex-direction:column;gap:14px;z-index:1}
.icon{width:76px;background:none;box-shadow:none;color:#fff;text-shadow:1px 1px #000;padding:2px;font-size:12px;line-height:1.2;min-width:0;height:auto}
.icon:active{box-shadow:none}.icon:focus-visible{outline:1px dotted #fff;outline-offset:-2px}
.ico{display:block;width:32px;height:32px;margin:0 auto 3px;image-rendering:pixelated}
.icon{width:84px}
</style>
<div id=icons>
<button class=icon onclick="show('main')"><img class=ico src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAABXUlEQVR4nLWXYa6EIAyEh5e9l9yMcjM8Wd8PrEERaBEnIXFd6HxQFroOChERa/opY7ny809j7r1/bbxtG2KMAMAAToguABFxCOG1OQAxr9QEEPN935cAtDRMAQCklKYNRpNQARDRlLlmnArgkBt3qTT89VgANEHNkH/WAUQEZq7arMwAIucinMPZ8sIwQ7HsSwCIst29WTWVAudm9uMiAOSNtozgRQryStybVZaDyJJhdV8VwKoLaRpg9YUk9QURuS5A6wp9YXzeD0eNwb3reKl5GdN7f96wFcDK8utJpXkFsLICaume1scUfF0FDQG0slRKrcK2C+C3PCjtz0aWjdqC7a+ApMvbgsp3mnK+C5B822Ckqf8SRMTSADAzD5+1/TiXTZf4lbk2UPlsGVNCi68T8xACYoyX41LzbOkn71DWEzLzL5VSel52HJvw64MnpVTP/JC8+PT8v3ld9A8qd46mHMKoJgAAAABJRU5ErkJggg==">550円サーバー</button>
<button class=icon onclick="show('games')"><svg class=ico viewBox="0 0 32 32" shape-rendering="crispEdges"><rect x="11" y="2" width="9" height="1" fill="#000"/><rect x="11" y="3" width="1" height="1" fill="#000"/><rect x="12" y="3" width="2" height="1" fill="#fff"/><rect x="14" y="3" width="5" height="1" fill="#f80000"/><rect x="19" y="3" width="1" height="1" fill="#000"/><rect x="11" y="4" width="1" height="1" fill="#000"/><rect x="12" y="4" width="1" height="1" fill="#fff"/><rect x="13" y="4" width="6" height="1" fill="#f80000"/><rect x="19" y="4" width="1" height="1" fill="#000"/><rect x="11" y="5" width="1" height="1" fill="#000"/><rect x="12" y="5" width="7" height="1" fill="#f80000"/><rect x="19" y="5" width="1" height="1" fill="#000"/><rect x="11" y="6" width="1" height="1" fill="#000"/><rect x="12" y="6" width="7" height="1" fill="#f80000"/><rect x="19" y="6" width="1" height="1" fill="#000"/><rect x="11" y="7" width="1" height="1" fill="#000"/><rect x="12" y="7" width="7" height="1" fill="#f80000"/><rect x="19" y="7" width="1" height="1" fill="#000"/><rect x="11" y="8" width="1" height="1" fill="#000"/><rect x="12" y="8" width="7" height="1" fill="#f80000"/><rect x="19" y="8" width="1" height="1" fill="#000"/><rect x="11" y="9" width="1" height="1" fill="#000"/><rect x="12" y="9" width="7" height="1" fill="#f80000"/><rect x="19" y="9" width="1" height="1" fill="#000"/><rect x="11" y="10" width="9" height="1" fill="#000"/><rect x="2" y="11" width="27" height="1" fill="#000"/><rect x="2" y="12" width="1" height="1" fill="#000"/><rect x="3" y="12" width="2" height="1" fill="#fff"/><rect x="5" y="12" width="5" height="1" fill="#f8f800"/><rect x="10" y="12" width="2" height="1" fill="#000"/><rect x="12" y="12" width="2" height="1" fill="#fff"/><rect x="14" y="12" width="5" height="1" fill="#00a800"/><rect x="19" y="12" width="2" height="1" fill="#000"/><rect x="21" y="12" width="2" height="1" fill="#fff"/><rect x="23" y="12" width="5" height="1" fill="#0058f8"/><rect x="28" y="12" width="1" height="1" fill="#000"/><rect x="2" y="13" width="1" height="1" fill="#000"/><rect x="3" y="13" width="1" height="1" fill="#fff"/><rect x="4" y="13" width="6" height="1" fill="#f8f800"/><rect x="10" y="13" width="2" height="1" fill="#000"/><rect x="12" y="13" width="1" height="1" fill="#fff"/><rect x="13" y="13" width="6" height="1" fill="#00a800"/><rect x="19" y="13" width="2" height="1" fill="#000"/><rect x="21" y="13" width="1" height="1" fill="#fff"/><rect x="22" y="13" width="6" height="1" fill="#0058f8"/><rect x="28" y="13" width="1" height="1" fill="#000"/><rect x="2" y="14" width="1" height="1" fill="#000"/><rect x="3" y="14" width="7" height="1" fill="#f8f800"/><rect x="10" y="14" width="2" height="1" fill="#000"/><rect x="12" y="14" width="7" height="1" fill="#00a800"/><rect x="19" y="14" width="2" height="1" fill="#000"/><rect x="21" y="14" width="7" height="1" fill="#0058f8"/><rect x="28" y="14" width="1" height="1" fill="#000"/><rect x="2" y="15" width="1" height="1" fill="#000"/><rect x="3" y="15" width="7" height="1" fill="#f8f800"/><rect x="10" y="15" width="2" height="1" fill="#000"/><rect x="12" y="15" width="7" height="1" fill="#00a800"/><rect x="19" y="15" width="2" height="1" fill="#000"/><rect x="21" y="15" width="7" height="1" fill="#0058f8"/><rect x="28" y="15" width="1" height="1" fill="#000"/><rect x="2" y="16" width="1" height="1" fill="#000"/><rect x="3" y="16" width="7" height="1" fill="#f8f800"/><rect x="10" y="16" width="2" height="1" fill="#000"/><rect x="12" y="16" width="7" height="1" fill="#00a800"/><rect x="19" y="16" width="2" height="1" fill="#000"/><rect x="21" y="16" width="7" height="1" fill="#0058f8"/><rect x="28" y="16" width="1" height="1" fill="#000"/><rect x="2" y="17" width="1" height="1" fill="#000"/><rect x="3" y="17" width="7" height="1" fill="#f8f800"/><rect x="10" y="17" width="2" height="1" fill="#000"/><rect x="12" y="17" width="7" height="1" fill="#00a800"/><rect x="19" y="17" width="2" height="1" fill="#000"/><rect x="21" y="17" width="7" height="1" fill="#0058f8"/><rect x="28" y="17" width="1" height="1" fill="#000"/><rect x="2" y="18" width="1" height="1" fill="#000"/><rect x="3" y="18" width="7" height="1" fill="#f8f800"/><rect x="10" y="18" width="2" height="1" fill="#000"/><rect x="12" y="18" width="7" height="1" fill="#00a800"/><rect x="19" y="18" width="2" height="1" fill="#000"/><rect x="21" y="18" width="7" height="1" fill="#0058f8"/><rect x="28" y="18" width="1" height="1" fill="#000"/><rect x="2" y="19" width="27" height="1" fill="#000"/><rect x="6" y="20" width="9" height="1" fill="#000"/><rect x="16" y="20" width="9" height="1" fill="#000"/><rect x="6" y="21" width="1" height="1" fill="#000"/><rect x="7" y="21" width="2" height="1" fill="#fff"/><rect x="9" y="21" width="5" height="1" fill="#f87800"/><rect x="14" y="21" width="1" height="1" fill="#000"/><rect x="16" y="21" width="1" height="1" fill="#000"/><rect x="17" y="21" width="2" height="1" fill="#fff"/><rect x="19" y="21" width="5" height="1" fill="#0000a8"/><rect x="24" y="21" width="1" height="1" fill="#000"/><rect x="6" y="22" width="1" height="1" fill="#000"/><rect x="7" y="22" width="1" height="1" fill="#fff"/><rect x="8" y="22" width="6" height="1" fill="#f87800"/><rect x="14" y="22" width="1" height="1" fill="#000"/><rect x="16" y="22" width="1" height="1" fill="#000"/><rect x="17" y="22" width="1" height="1" fill="#fff"/><rect x="18" y="22" width="6" height="1" fill="#0000a8"/><rect x="24" y="22" width="1" height="1" fill="#000"/><rect x="6" y="23" width="1" height="1" fill="#000"/><rect x="7" y="23" width="7" height="1" fill="#f87800"/><rect x="14" y="23" width="1" height="1" fill="#000"/><rect x="16" y="23" width="1" height="1" fill="#000"/><rect x="17" y="23" width="7" height="1" fill="#0000a8"/><rect x="24" y="23" width="1" height="1" fill="#000"/><rect x="6" y="24" width="1" height="1" fill="#000"/><rect x="7" y="24" width="7" height="1" fill="#f87800"/><rect x="14" y="24" width="1" height="1" fill="#000"/><rect x="16" y="24" width="1" height="1" fill="#000"/><rect x="17" y="24" width="7" height="1" fill="#0000a8"/><rect x="24" y="24" width="1" height="1" fill="#000"/><rect x="6" y="25" width="1" height="1" fill="#000"/><rect x="7" y="25" width="7" height="1" fill="#f87800"/><rect x="14" y="25" width="1" height="1" fill="#000"/><rect x="16" y="25" width="1" height="1" fill="#000"/><rect x="17" y="25" width="7" height="1" fill="#0000a8"/><rect x="24" y="25" width="1" height="1" fill="#000"/><rect x="6" y="26" width="1" height="1" fill="#000"/><rect x="7" y="26" width="7" height="1" fill="#f87800"/><rect x="14" y="26" width="1" height="1" fill="#000"/><rect x="16" y="26" width="1" height="1" fill="#000"/><rect x="17" y="26" width="7" height="1" fill="#0000a8"/><rect x="24" y="26" width="1" height="1" fill="#000"/><rect x="6" y="27" width="1" height="1" fill="#000"/><rect x="7" y="27" width="7" height="1" fill="#f87800"/><rect x="14" y="27" width="1" height="1" fill="#000"/><rect x="16" y="27" width="1" height="1" fill="#000"/><rect x="17" y="27" width="7" height="1" fill="#0000a8"/><rect x="24" y="27" width="1" height="1" fill="#000"/><rect x="6" y="28" width="9" height="1" fill="#000"/><rect x="16" y="28" width="9" height="1" fill="#000"/></svg>ゲーム</button>
<button class=icon onclick="show('rank')"><svg class=ico viewBox="0 0 32 32" shape-rendering="crispEdges"><rect x="8" y="2" width="16" height="1" fill="#000"/><rect x="8" y="3" width="1" height="1" fill="#000"/><rect x="9" y="3" width="14" height="1" fill="#f8f800"/><rect x="23" y="3" width="1" height="1" fill="#000"/><rect x="5" y="4" width="3" height="1" fill="#000"/><rect x="24" y="4" width="3" height="1" fill="#000"/><rect x="5" y="5" width="1" height="1" fill="#000"/><rect x="6" y="5" width="1" height="1" fill="#a8a800"/><rect x="7" y="5" width="2" height="1" fill="#000"/><rect x="9" y="5" width="14" height="1" fill="#f8f800"/><rect x="23" y="5" width="2" height="1" fill="#000"/><rect x="25" y="5" width="1" height="1" fill="#a8a800"/><rect x="26" y="5" width="1" height="1" fill="#000"/><rect x="5" y="6" width="1" height="1" fill="#000"/><rect x="6" y="6" width="1" height="1" fill="#a8a800"/><rect x="7" y="6" width="2" height="1" fill="#000"/><rect x="9" y="6" width="14" height="1" fill="#f8f800"/><rect x="23" y="6" width="2" height="1" fill="#000"/><rect x="25" y="6" width="1" height="1" fill="#a8a800"/><rect x="26" y="6" width="1" height="1" fill="#000"/><rect x="5" y="7" width="1" height="1" fill="#000"/><rect x="6" y="7" width="1" height="1" fill="#a8a800"/><rect x="7" y="7" width="2" height="1" fill="#000"/><rect x="9" y="7" width="14" height="1" fill="#f8f800"/><rect x="23" y="7" width="2" height="1" fill="#000"/><rect x="25" y="7" width="1" height="1" fill="#a8a800"/><rect x="26" y="7" width="1" height="1" fill="#000"/><rect x="5" y="8" width="1" height="1" fill="#000"/><rect x="6" y="8" width="1" height="1" fill="#a8a800"/><rect x="7" y="8" width="2" height="1" fill="#000"/><rect x="9" y="8" width="14" height="1" fill="#f8f800"/><rect x="23" y="8" width="2" height="1" fill="#000"/><rect x="25" y="8" width="1" height="1" fill="#a8a800"/><rect x="26" y="8" width="1" height="1" fill="#000"/><rect x="5" y="9" width="1" height="1" fill="#000"/><rect x="6" y="9" width="1" height="1" fill="#a8a800"/><rect x="7" y="9" width="1" height="1" fill="#000"/><rect x="9" y="9" width="1" height="1" fill="#000"/><rect x="10" y="9" width="12" height="1" fill="#f8f800"/><rect x="22" y="9" width="1" height="1" fill="#000"/><rect x="24" y="9" width="1" height="1" fill="#000"/><rect x="25" y="9" width="1" height="1" fill="#a8a800"/><rect x="26" y="9" width="1" height="1" fill="#000"/><rect x="5" y="10" width="1" height="1" fill="#000"/><rect x="6" y="10" width="1" height="1" fill="#a8a800"/><rect x="7" y="10" width="1" height="1" fill="#000"/><rect x="9" y="10" width="1" height="1" fill="#000"/><rect x="10" y="10" width="12" height="1" fill="#f8f800"/><rect x="22" y="10" width="1" height="1" fill="#000"/><rect x="24" y="10" width="1" height="1" fill="#000"/><rect x="25" y="10" width="1" height="1" fill="#a8a800"/><rect x="26" y="10" width="1" height="1" fill="#000"/><rect x="10" y="11" width="1" height="1" fill="#000"/><rect x="11" y="11" width="10" height="1" fill="#f8f800"/><rect x="21" y="11" width="1" height="1" fill="#000"/><rect x="10" y="12" width="1" height="1" fill="#000"/><rect x="11" y="12" width="10" height="1" fill="#f8f800"/><rect x="21" y="12" width="1" height="1" fill="#000"/><rect x="11" y="13" width="1" height="1" fill="#000"/><rect x="12" y="13" width="8" height="1" fill="#f8f800"/><rect x="20" y="13" width="1" height="1" fill="#000"/><rect x="11" y="14" width="1" height="1" fill="#000"/><rect x="12" y="14" width="8" height="1" fill="#f8f800"/><rect x="20" y="14" width="1" height="1" fill="#000"/><rect x="12" y="15" width="1" height="1" fill="#000"/><rect x="13" y="15" width="6" height="1" fill="#f8f800"/><rect x="19" y="15" width="1" height="1" fill="#000"/><rect x="14" y="16" width="4" height="1" fill="#000"/><rect x="14" y="17" width="1" height="1" fill="#000"/><rect x="15" y="17" width="2" height="1" fill="#f8f800"/><rect x="17" y="17" width="1" height="1" fill="#000"/><rect x="14" y="18" width="1" height="1" fill="#000"/><rect x="15" y="18" width="2" height="1" fill="#f8f800"/><rect x="17" y="18" width="1" height="1" fill="#000"/><rect x="14" y="19" width="1" height="1" fill="#000"/><rect x="15" y="19" width="2" height="1" fill="#f8f800"/><rect x="17" y="19" width="1" height="1" fill="#000"/><rect x="14" y="20" width="4" height="1" fill="#000"/><rect x="8" y="21" width="16" height="1" fill="#000"/><rect x="8" y="22" width="1" height="1" fill="#000"/><rect x="9" y="22" width="14" height="1" fill="#c3c3c3"/><rect x="23" y="22" width="1" height="1" fill="#000"/><rect x="8" y="23" width="1" height="1" fill="#000"/><rect x="9" y="23" width="14" height="1" fill="#c3c3c3"/><rect x="23" y="23" width="1" height="1" fill="#000"/><rect x="8" y="24" width="1" height="1" fill="#000"/><rect x="9" y="24" width="14" height="1" fill="#c3c3c3"/><rect x="23" y="24" width="1" height="1" fill="#000"/><rect x="8" y="25" width="1" height="1" fill="#000"/><rect x="9" y="25" width="14" height="1" fill="#c3c3c3"/><rect x="23" y="25" width="1" height="1" fill="#000"/><rect x="8" y="26" width="16" height="1" fill="#000"/></svg>ランキング</button>
<button class=icon onclick="show('auth')"><svg class=ico viewBox="0 0 32 32" shape-rendering="crispEdges"><rect x="7" y="3" width="4" height="1" fill="#f8f800"/><rect x="5" y="4" width="8" height="1" fill="#f8f800"/><rect x="4" y="5" width="3" height="1" fill="#f8f800"/><rect x="11" y="5" width="3" height="1" fill="#f8f800"/><rect x="4" y="6" width="2" height="1" fill="#f8f800"/><rect x="12" y="6" width="2" height="1" fill="#f8f800"/><rect x="3" y="7" width="2" height="1" fill="#f8f800"/><rect x="13" y="7" width="2" height="1" fill="#f8f800"/><rect x="3" y="8" width="2" height="1" fill="#f8f800"/><rect x="13" y="8" width="2" height="1" fill="#f8f800"/><rect x="3" y="9" width="2" height="1" fill="#f8f800"/><rect x="13" y="9" width="2" height="1" fill="#f8f800"/><rect x="3" y="10" width="2" height="1" fill="#f8f800"/><rect x="13" y="10" width="2" height="1" fill="#f8f800"/><rect x="4" y="11" width="2" height="1" fill="#f8f800"/><rect x="12" y="11" width="2" height="1" fill="#f8f800"/><rect x="4" y="12" width="3" height="1" fill="#f8f800"/><rect x="11" y="12" width="4" height="1" fill="#f8f800"/><rect x="5" y="13" width="11" height="1" fill="#f8f800"/><rect x="7" y="14" width="4" height="1" fill="#f8f800"/><rect x="13" y="14" width="4" height="1" fill="#f8f800"/><rect x="14" y="15" width="4" height="1" fill="#f8f800"/><rect x="15" y="16" width="4" height="1" fill="#f8f800"/><rect x="16" y="17" width="4" height="1" fill="#f8f800"/><rect x="17" y="18" width="4" height="1" fill="#f8f800"/><rect x="18" y="19" width="4" height="1" fill="#f8f800"/><rect x="19" y="20" width="7" height="1" fill="#f8f800"/><rect x="20" y="21" width="4" height="1" fill="#f8f800"/><rect x="21" y="22" width="4" height="1" fill="#f8f800"/><rect x="22" y="23" width="7" height="1" fill="#f8f800"/><rect x="23" y="24" width="4" height="1" fill="#f8f800"/><rect x="24" y="25" width="4" height="1" fill="#f8f800"/><rect x="25" y="26" width="3" height="1" fill="#f8f800"/><rect x="26" y="27" width="2" height="1" fill="#f8f800"/></svg>新規登録/ログイン</button>
</div>
<div class=modal id=main style="display:block"><div class=win style="width:min(460px,94vw)"><div class=bar><span class=title>青い箱の研究室の550円サーバー</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('main')"><i class=cls></i></button></span></div>
<p>訪問者カウンタ</p><div class=count>$N</div>
<p>あなたは ${VID} 番目の訪問者です</p>
EOF
[ -n "$WHO" ] && echo "<p>ログイン中: ${WHO}番</p>"
[ -n "$MSG" ] && echo "<p>$MSG</p>"
cat <<EOF
<p><button onclick="show('auth')">新規登録/ログイン</button></p>
<p><button onclick="show('games')" style="margin-right:6px">ゲーム</button><button onclick="show('rank')">ランキング</button></p>
</div></div>

<div class=modal id=auth><div class=win><div class=bar><span class=title>新規登録/ログイン</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('auth')"><i class=cls></i></button></span></div>
<p><button onclick="hide('auth');show('reg')">新規登録</button> <button onclick="hide('auth');show('login')">ログイン</button></p></div></div>

<div class=modal id=reg><div class=win><div class=bar><span class=title>新規登録</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('reg')"><i class=cls></i></button></span></div>
<p>あなたは ${VID} 番目の訪問者です</p>
<form method=post><input type=hidden name=action value=register>
<p><input name=pass type=password placeholder="パスワード" style="width:180px"></p>
<button>決定</button></form></div></div>

<div class=modal id=login><div class=win><div class=bar><span class=title>ログイン</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('login')"><i class=cls></i></button></span></div>
<form method=post><input type=hidden name=action value=login>
<p>あなたは何人目の訪問者？ <input name=num size=6 style="width:70px"></p>
<p><input name=pass type=password placeholder="パスワード" style="width:180px"></p>
<button>ログイン</button></form></div></div>

<div class=modal id=games><div class=win><div class=bar><span class=title>ゲーム</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('games')"><i class=cls></i></button></span></div>
<p><button onclick="play()">Z軸テトリス</button></p>
</div></div>

<div class=modal id=game><div class=win><div class=bar><span class=title>Z軸テトリス</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('game')"><i class=cls></i></button></span></div>
<iframe id=frame></iframe></div></div>

<div class=modal id=rank><div class=win><div class=bar><span class=title>ランキング</span><span class=btns><button class=x onclick="minWin(this)"><i class=min></i></button><button class=x onclick="maxWin(this)"><i></i></button><button class="x close" onclick="hide('rank')"><i class=cls></i></button></span></div>
<form method=post><input type=hidden name=action value=search>
<input name=q size=6 placeholder="番号" required pattern="[0-9]+" style="width:80px"> <button>ユーザー検索</button></form>
<pre>
EOF
RANK=$(sort -t: -k2 -nr "$SCORES" | head -20 | sed 's/^\([0-9]*\):/\1番  /')
if [ -n "$RANK" ]; then printf '%s\n' "$RANK"; else echo 'まだ記録なし'; fi
cat <<'EOF'
</pre></div></div>
<div id=startmenu style="display:none;position:fixed;left:2px;bottom:30px;width:230px;background:linear-gradient(90deg,#000080 0 24px,#c0c0c0 24px);padding:3px 3px 3px 27px;z-index:10000;box-shadow:inset -1px -1px #0a0a0a,inset 1px 1px #dfdfdf,inset -2px -2px #808080,inset 2px 2px #fff">
<span style="position:absolute;left:4px;top:6px;writing-mode:vertical-rl;color:#fff;font-weight:bold;font-size:15px;letter-spacing:1px">青い箱の研究室</span><button style="display:block;width:100%;text-align:left;box-shadow:none" onclick="toggleStart();show('main')">青い箱の研究室の550円サーバー</button>
<button style="display:block;width:100%;text-align:left;box-shadow:none" onclick="toggleStart();show('auth')">新規登録/ログイン</button>
<button style="display:block;width:100%;text-align:left;box-shadow:none" onclick="toggleStart();show('games')">ゲーム</button>
<button style="display:block;width:100%;text-align:left;box-shadow:none" onclick="toggleStart();show('rank')">ランキング</button></div>
<div id=taskbar><button id=startbtn onclick="toggleStart()"><b>スタート</b></button><span id=tasksp style="flex:1"></span><span id=clock style="align-self:center;padding:2px 8px;box-shadow:inset -1px -1px #fff,inset 1px 1px #808080"></span></div>
<script>

function setMode(m){document.body.classList.toggle('mobile',m=='mobile');
 
 try{localStorage.setItem('viewmode',m)}catch(e){}}
let savedMode='';try{savedMode=localStorage.getItem('viewmode')||''}catch(e){}
setMode(savedMode||((innerWidth<=700||(matchMedia('(pointer:coarse)').matches&&innerWidth<900))?'mobile':'pc'));
let zTop=10;function tick(){const d=new Date();document.getElementById('clock').textContent=d.getHours()+':'+String(d.getMinutes()).padStart(2,'0')}tick();setInterval(tick,1000);
function toggleStart(){const m=document.getElementById('startmenu');m.style.display=m.style.display=='block'?'none':'block'}
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#startmenu,#startbtn'))document.getElementById('startmenu').style.display='none'});
function syncTask(){document.querySelectorAll('.modal').forEach(m=>{let t=document.querySelector('#taskbar [data-win="'+m.id+'"]');
 if(m.style.display=='block'||t){if(!t){t=document.createElement('button');t.dataset.win=m.id;t.textContent=m.querySelector('.bar .title').textContent;
  t.onclick=()=>{if(m.style.display=='block'&&!m.querySelector('.win').classList.contains('inactive'))minWin(m.querySelector('.bar button'));
   else{m.style.display='block';front(m.querySelector('.win'))}};
  document.getElementById('taskbar').insertBefore(t,document.getElementById('tasksp'))}
  t.classList.toggle('on',m.style.display=='block'&&!m.querySelector('.win').classList.contains('inactive'))}})}
function front(w){document.querySelectorAll('.modal .win').forEach(x=>x.classList.add('inactive'));w.classList.remove('inactive');w.style.zIndex=++zTop;syncTask()}
function show(id){const m=document.getElementById(id),w=m.querySelector('.win');m.style.display='block';const n=document.querySelectorAll('.modal[style*="block"]').length;if(!w.dataset.placed){const room=Math.max(0,(innerWidth-w.offsetWidth)/2-12);const off=Math.max(-room,Math.min(n*28,room));const top=Math.max(4,Math.min(innerHeight*0.16+n*28,innerHeight-34-w.offsetHeight));w.style.top=top+'px';w.style.left='calc(50% + '+off+'px)';w.dataset.placed=1}front(w)}
function frontNext(){let best=null,bz=-1;document.querySelectorAll('.modal').forEach(m=>{if(m.style.display=='block'){const w=m.querySelector('.win'),z=+w.style.zIndex||0;if(z>bz){bz=z;best=w}}});if(best)front(best)}
function hide(id){document.getElementById(id).style.display='none';if(id=='game')document.getElementById('frame').src='about:blank';
 const t=document.querySelector('#taskbar [data-win="'+id+'"]');if(t)t.remove();frontNext();syncTask()}
function rect(w){const r=w.getBoundingClientRect();w.style.transform='none';w.style.margin='0';w.style.left=r.left+'px';w.style.top=r.top+'px';w.style.width=r.width+'px';w.style.height=r.height+'px';return r}
function maxWin(b){const w=b.closest('.win');
 if(w.dataset.max){const o=JSON.parse(w.dataset.old);w.style.left=o.l+'px';w.style.top=o.t+'px';w.style.width=o.w+'px';w.style.height=o.h+'px';delete w.dataset.max;w.classList.remove('maxed');w.style.maxWidth='96vw';b.innerHTML='<i></i>';const g=w.querySelector('.grip');if(g)g.style.display=''}
 else{const r=rect(w);w.dataset.old=JSON.stringify({l:r.left,t:r.top,w:r.width,h:r.height});w.dataset.max=1;w.classList.add('maxed');
  w.style.left='0';w.style.top='0';w.style.width='100vw';w.style.height='calc(100vh - 30px)';w.style.maxWidth='none';b.innerHTML='<i class=res></i>';const g=w.querySelector('.grip');if(g)g.style.display='none'}
 front(w)}
function minWin(b){const m=b.closest('.modal');m.style.display='none';frontNext();syncTask()}
function play(){hide('games');show('game');document.getElementById('frame').src='/games/tetris.html'}
document.querySelectorAll('.modal .win').forEach(w=>{
 const g=document.createElement('div');g.className='grip';w.appendChild(g);
 w.addEventListener('pointerdown',()=>front(w));
 function drag(e,mode){if(document.body.classList.contains('mobile'))return;if(e.target.closest('button'))return;if(w.dataset.max)return;
  const r=rect(w),sx=e.clientX,sy=e.clientY;front(w);
  const fr=w.querySelector('iframe');if(fr)fr.style.pointerEvents='none';
  function mv(ev){if(mode=='move'){w.style.left=Math.min(Math.max(ev.clientX-(sx-r.left),140-r.width),innerWidth-60)+'px';
    w.style.top=Math.min(Math.max(ev.clientY-(sy-r.top),0),innerHeight-90)+'px'}
   else{w.style.width=Math.min(innerWidth-4,Math.max(280,r.width+ev.clientX-sx))+'px';w.style.height=Math.min(innerHeight-34-r.top,Math.max(140,r.height+ev.clientY-sy))+'px'}}
  function up(){document.removeEventListener('pointermove',mv);document.removeEventListener('pointerup',up);if(fr)fr.style.pointerEvents=''}
  document.addEventListener('pointermove',mv);document.addEventListener('pointerup',up);e.preventDefault()}
 w.querySelector('.bar').addEventListener('pointerdown',e=>drag(e,'move'));
 w.querySelector('.bar').addEventListener('dblclick',e=>{if(!e.target.closest('button'))maxWin(w.querySelectorAll('.bar button')[1])});
 g.addEventListener('pointerdown',e=>drag(e,'size'));
});
syncTask();
</script>
EOF
