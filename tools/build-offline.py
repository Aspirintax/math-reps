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
i=s.index("<script>"); s=s[:i]+boot+s[i:]
rep('try{const t=localStorage.getItem("mathreps");if(t)S=normalize(JSON.parse(t))}catch(e){}','try{const t=localStorage.getItem("mathreps");if(t)S=normalize(JSON.parse(t))}catch(e){}\nif(window.STANDALONE)S.kb="native";')
rep('function renderTypeBtn(){','function renderTypeBtn(){if(window.STANDALONE){$("typeBtn").hidden=true;S.kb="native"}')
# Home screen tags must sit in <head>: iPadOS ignores an apple-touch-icon placed in <body>.
rep('</head>','<title>Math Reps</title><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" sizes="180x180" href="icon-180.png"><link rel="icon" type="image/png" href="icon-192.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Math Reps"><meta name="theme-color" content="#F4F7F5"></head>')
rep('<p class="sync" id="sync">Saved on this device</p>','<p class="sync" id="sync">Saved on this device</p>\n<div class="bk" id="bk"><span id="bkAge"></span><button type="button" class="btn" id="bkOut">Back up progress</button><label class="btn" for="bkIn">Restore from backup</label><input type="file" id="bkIn" accept=".json,application/json" hidden></div>')
rep('.pnew[hidden]{display:none}','.pnew[hidden]{display:none}.bk label.btn{display:inline-flex;align-items:center}.bk{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center;font-size:13px;color:var(--muted);margin-top:6px}.bk .btn{font-size:14px;min-height:40px;padding:8px 14px}.bkwarn{color:var(--warn);font-weight:600}')
# Offline: no handwriting reader. The pad is scratch paper only; answers go in the answer field (Scribble or typing).
rep('function drawZone(c){','function drawZone(c){if(window.STANDALONE)return;')
rep('function placePadGo(){','function placePadGo(){if(window.STANDALONE){const b=document.getElementById("padGo");if(b)b.hidden=true;return}')
rep("""padFallback("Reading handwriting isn't available right now, so type this one.")""","""padFallback(window.STANDALONE?"Write your answer in the answer field at the top (Scribble turns Pencil writing into numbers), then Check. The pad is for working it out.":"Reading handwriting isn't available right now, so type this one.");try{$("ans").focus()}catch(e){}""")
rep('inp.placeholder=cur.kind==="div"?"e.g. 24 R1":"Answer";','inp.placeholder=cur.kind==="div"?"e.g. 24 R1":window.STANDALONE?"Write answer here":"Answer";')
rep("async function padCheck(){","async function padCheck(){if(window.STANDALONE){padFallback('Write your answer in the answer field at the top (with the Pencil, Scribble turns your writing into numbers), then Check. The pad is scratch paper.');try{$('ans').focus()}catch(e){}return}")
s=s.replace('.bk label.btn{','#padGo{display:none!important}.bk label.btn{',1)
rep("Write your final answer in the ANSWER box (bottom right), then tap Check right under it.","Work it out here, then write your final answer in the answer field at the top left (Scribble turns Pencil writing into numbers) and tap Check.")
j=s.rindex("</body>"); s=s[:j]+backup+s[j:]
open("index.html","w").write(s)
sw=open("sw.js").read(); n=int(re.search(r'mathreps-v(\d+)',sw).group(1))+1
open("sw.js","w").write(re.sub(r'mathreps-v\d+','mathreps-v%d'%n,sw)); print("built, cache v%d"%n)
