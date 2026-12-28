"""Build the offline edition from the Claude-hosted Math Reps page.
   Usage (from the repo root): python3 tools/build-offline.py path/to/math-reps.html
   Reads the offline-only pieces (first-run progress, backup panel) from the current index.html,
   writes a new index.html, and bumps the cache name in sw.js so installed copies refresh."""
import sys
import json,re
s=open(sys.argv[1]).read()
def rep(a,b):
    global s
    assert s.count(a)==1,"anchor moved: "+a[:60]; s=s.replace(a,b)
off=open("index.html").read()
boot=off[off.index("<script>\nwindow.STANDALONE=true;"):]; boot=boot[:boot.index("</script>")+10]
backup=off[off.index("<script>\n/* ---------- Backups:"):]; backup=backup[:backup.index("</script>")+10]
sw0=open("sw.js").read(); BUILD=int(re.search(r'mathreps-v(\d+)',sw0).group(1))+1
boot=re.sub(r'window\.BUILD=\d+;','',boot).replace("window.STANDALONE=true;","window.STANDALONE=true;window.BUILD=%d;"%BUILD,1)
i=s.index("<script>"); s=s[:i]+boot+s[i:]
# Home screen tags must sit in <head>: iPadOS ignores an apple-touch-icon placed in <body>.
rep('</head>','<title>Math Reps</title><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" sizes="180x180" href="icon-180.png"><link rel="icon" type="image/png" href="icon-192.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Math Reps"><meta name="theme-color" content="#F4F7F5"></head>')
rep('<p class="sync" id="sync">Saved on this device</p>','<p class="sync" id="sync">Saved on this device</p>\n<div class="bk" id="bk"><span id="bkAge"></span><button type="button" class="btn" id="bkOut">Back up progress</button><label class="btn" for="bkIn">Restore from backup</label><input type="file" id="bkIn" accept=".json,application/json" hidden></div>')
rep('.pnew[hidden]{display:none}','.pnew[hidden]{display:none}.updbar{display:flex;justify-content:flex-end;align-items:center;gap:10px;padding:8px max(16px,env(safe-area-inset-right,0px)) 0;font-size:13px;color:var(--muted)}.updbar .btn{font-size:14px;min-height:40px;padding:6px 14px}.bk label.btn{display:inline-flex;align-items:center}.bk{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center;font-size:13px;color:var(--muted);margin-top:6px}.bk .btn{font-size:14px;min-height:40px;padding:8px 14px}.bkwarn{color:var(--warn);font-weight:600}')
rep('try{const t=localStorage.getItem("mathreps");if(t)S=normalize(JSON.parse(t))}catch(e){}','try{const t=localStorage.getItem("mathreps");if(t)S=normalize(JSON.parse(t))}catch(e){}\n/* one time: earlier offline builds forced typing; turn the pad back on now that it can read */\ntry{if(window.STANDALONE&&!localStorage.getItem("mathreps-hwOn")){S.kb="pad";localStorage.setItem("mathreps-hwOn","1")}}catch(e){}')
# Offline handwriting: the ANSWER box is read on the device by tools/hw.js instead of by Claude.
rep("""if(!sampler){padFallback("Reading handwriting isn't available right now, so type this one.");return}""","""if(!sampler&&!window.HW){padFallback("Reading handwriting isn't available right now, so type this one.");return}""")
rep("""const blob=await zoneBlob();
    const v=await readJSON(sampler,prompt,blob);""","""const v=window.HW?HW.read(strokes.filter(inZone),cur):await readJSON(sampler,prompt,await zoneBlob());""")
rep("""    $("ans").value=a;$("ans").hidden=false;
    check();""","""    $("ans").value=a;$("ans").hidden=false;
    check();if(window.HW&&answered&&!$("fb").classList.contains("bad"))HW.learn(a);""")
rep("""$("wrote").onclick=()=>{row.remove();""","""$("wrote").onclick=()=>{if(window.HW)HW.learn(right);row.remove();""")
hw="<script>\nwindow.HW_MODEL="+open("tools/hw-model.json").read()+";\n</script>\n<script>\n"+open("tools/hw.js").read()+"\n</script>\n"
j=s.rindex("</body>"); s=s[:j]+hw+backup+s[j:]
open("index.html","w").write(s)
sw=open("sw.js").read(); n=int(re.search(r'mathreps-v(\d+)',sw).group(1))+1
open("sw.js","w").write(re.sub(r'mathreps-v\d+','mathreps-v%d'%n,sw)); print("built, cache v%d"%n)
