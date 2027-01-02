window.__vid = localStorage.getItem("vid") || "";
fetch('tunnel-url.txt?x='+Date.now()).then(r=>r.text()).then(t=>{const u=t.trim();if(/^https:\/\/[a-z-]+\.trycloudflare\.com$/.test(u))location.replace(u+'/cgi-bin/site'+(window.__vid?'?vid='+window.__vid:''));else s.textContent='準備中';}).catch(()=>s.textContent='準備中');
