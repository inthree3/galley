#!/usr/bin/env python3
"""Local split-pane LaTeX editor with live PDF preview and provenance tracking.

Edit on the left -> auto-save -> tectonic recompile -> live PDF refresh on the right.
External edits (from another editor or an AI coding agent) are detected automatically,
recorded as `agent` in .provenance/, and reflected in both the editor and preview.

Usage:
  python3 preview.py
  python3 preview.py --dir ./paper --main main.tex --max-pages 8 --port 23630
"""
import argparse
import http.server
import json
import os
import shutil
import subprocess
import threading
import time
import urllib.parse
import webbrowser

import provenance

ROOT = os.path.realpath(os.getcwd())
MAIN = "main.tex"
PDF_REL = "main.pdf"
MAX_PAGES = None
WATCH_EXT = (".tex", ".bib", ".cls", ".sty", ".pdf", ".png", ".jpg", ".eps")
EDIT_EXT = (".tex", ".bib")
state = {"version": 0, "status": "compiling", "log": ""}
lock = threading.Lock()

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>LaTeX Live Preview</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/codemirror.min.css">
<style>
 *{box-sizing:border-box}
 html,body{margin:0;height:100%;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-size:13px}
 body{display:flex;flex-direction:column;background:#525659}
 #top{display:flex;align-items:center;gap:10px;padding:6px 12px;background:#323639;color:#fff;flex-wrap:wrap}
 #top.err{background:#a33}
 #bar{flex:1;min-width:200px}
 .grp{display:flex;gap:4px;align-items:center;white-space:nowrap}
 button,select{background:#555;color:#fff;border:0;border-radius:4px;padding:3px 9px;font-size:13px;cursor:pointer}
 button:hover{background:#777}
 button:disabled{opacity:.6;cursor:default}
 #pct{min-width:44px;text-align:center}
 #save{min-width:72px;opacity:.8}
 #main{flex:1;display:flex;min-height:0}
 #edpane{width:50%;display:flex;flex-direction:column;background:#fff;min-width:0}
 #edpane.hidden{display:none}
 #split{width:6px;cursor:col-resize;background:#3a3d40}
 #edpane.hidden + #split{display:none}
 .CodeMirror{flex:1;height:auto;font:13px/1.5 Menlo,Monaco,Consolas,monospace}
 #pages{flex:1;overflow:auto;display:flex;flex-direction:column;align-items:center;gap:12px;padding:12px}
 canvas{background:#fff;box-shadow:0 1px 4px #0006;flex:none}
 pre{white-space:pre-wrap;color:#fdd;margin:6px 0 0;max-height:30vh;overflow:auto}
</style>
</head>
<body>
<div id="top">
 <div class="grp">
  <button id="toggle" title="Show/hide editor">Editor</button>
  <select id="file"></select>
  <span id="save"></span>
 </div>
 <div id="bar">Loading…</div>
 <div class="grp">
  <button id="out" title="Zoom out">−</button>
  <span id="pct"></span>
  <button id="in" title="Zoom in">+</button>
  <button id="fit" title="Fit width">Fit width</button>
  <button id="pdf" title="Compile latest edits and download PDF">Download PDF</button>
 </div>
</div>
<div id="main">
 <div id="edpane"><textarea id="ed"></textarea></div>
 <div id="split"></div>
 <div id="pages"></div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/codemirror.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/mode/stex/stex.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>
<script>
pdfjsLib.GlobalWorkerOptions.workerSrc="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
const $=id=>document.getElementById(id);
const store={
  get(k,d){try{return localStorage.getItem(k)??d}catch(e){return d}},
  set(k,v){try{localStorage.setItem(k,v)}catch(e){}}
};

// ── Editor ─────────────────────────────
const cm=CodeMirror.fromTextArea($('ed'),{
  mode:'stex',
  lineNumbers:true,
  lineWrapping:true,
  extraKeys:{'Cmd-S':()=>save(),'Ctrl-S':()=>save()}
});
let cur=store.get('file',''),mtime=0,dirty=false,loading=false,timer=null;
let lastFilesKey='',pdfStem='paper',maxPages=null;
const saveEl=$('save');
function mark(t){saveEl.textContent=t}

async function load(f){
  const r=await fetch('/src?file='+encodeURIComponent(f),{cache:'no-store'});
  if(!r.ok)return;
  const j=await r.json();
  cur=f;store.set('file',f);mtime=j.mtime;loading=true;
  const pos=cm.getCursor(),sc=cm.getScrollInfo();
  cm.setValue(j.text);cm.setCursor(pos);cm.scrollTo(sc.left,sc.top);cm.clearHistory();
  loading=false;dirty=false;mark('Saved');
}

async function save(force){
  clearTimeout(timer);
  if((!dirty&&!force)||!cur)return;
  mark('Saving…');
  const r=await fetch('/src?file='+encodeURIComponent(cur)+(force?'&force=1':''),
    {method:'POST',headers:{'X-Base-Mtime':String(mtime)},body:cm.getValue()});
  if(r.status===409){
    if(confirm(`"${cur}" was modified externally.\nOK: overwrite with your editor changes\nCancel: reload external changes (discard your edits)`)){
      return save(true);
    }
    return load(cur);
  }
  if(!r.ok){mark('Save failed');return;}
  const j=await r.json();mtime=j.mtime;dirty=false;mark('Saved');
}

cm.on('change',()=>{
  if(loading)return;
  dirty=true;mark('Modified');
  clearTimeout(timer);timer=setTimeout(save,800);
});
$('file').onchange=async e=>{await save();load(e.target.value);};
$('toggle').onclick=()=>{
  $('edpane').classList.toggle('hidden');
  store.set('ed',$('edpane').classList.contains('hidden')?'0':'1');
  cm.refresh();
};
if(store.get('ed','1')==='0')$('edpane').classList.add('hidden');

// Drag divider to resize panes
$('split').onmousedown=e=>{
  e.preventDefault();
  const mv=ev=>{
    const w=Math.min(85,Math.max(15,ev.clientX/innerWidth*100));
    $('edpane').style.width=w+'%';
  };
  const up=()=>{
    removeEventListener('mousemove',mv);
    removeEventListener('mouseup',up);
    cm.refresh();draw();
  };
  addEventListener('mousemove',mv);
  addEventListener('mouseup',up);
};

// ── PDF Preview ────────────────────────
let shown=-1,pdf=null,zoom=parseFloat(store.get('zoom','1'))||1;
const box=$('pages'),top_=$('top'),bar=$('bar');

async function draw(){
  if(!pdf)return;
  $('pct').textContent=Math.round(zoom*100)+'%';
  const dpr=devicePixelRatio||1,frag=document.createDocumentFragment();
  const yr=box.scrollTop/Math.max(1,box.scrollHeight);
  for(let i=1;i<=pdf.numPages;i++){
    const p=await pdf.getPage(i),vp=p.getViewport({scale:zoom*dpr*96/72});
    const c=document.createElement('canvas');
    c.width=vp.width;c.height=vp.height;c.style.width=(vp.width/dpr)+'px';
    await p.render({canvasContext:c.getContext('2d'),viewport:vp}).promise;
    frag.appendChild(c);
  }
  box.replaceChildren(frag);
  box.scrollTop=yr*box.scrollHeight;
}
function setZoom(z){
  zoom=Math.min(4,Math.max(0.3,Math.round(z*100)/100));
  store.set('zoom',zoom);draw();
}
async function fitWidth(){
  if(!pdf)return;
  const p=await pdf.getPage(1);
  setZoom((box.clientWidth-40)/p.getViewport({scale:96/72}).width);
}
$('in').onclick=()=>setZoom(zoom*1.2);
$('out').onclick=()=>setZoom(zoom/1.2);
$('fit').onclick=fitWidth;

// ── PDF Download ───────────────────────
async function downloadPdf(){
  const btn=$('pdf'),label=btn.textContent;
  btn.disabled=true;btn.textContent='Preparing…';
  try{
    const before=(await (await fetch('/status',{cache:'no-store'})).json()).version;
    const wasDirty=dirty;await save();
    let s;
    for(let i=0;i<120;i++){
      s=await (await fetch('/status',{cache:'no-store'})).json();
      if(s.status!=='compiling'&&(!wasDirty||s.version!==before||s.status==='error'))break;
      await new Promise(r=>setTimeout(r,500));
    }
    if(s.status==='error'&&!confirm('There is a compile error. Download the last successful PDF?'))return;
    const d=new Date(),pad=n=>String(n).padStart(2,'0');
    const a=document.createElement('a');
    a.href='/pdf?v='+Date.now();
    a.download=`${pdfStem}-${d.getFullYear()}${pad(d.getMonth()+1)}${pad(d.getDate())}-${pad(d.getHours())}${pad(d.getMinutes())}.pdf`;
    document.body.appendChild(a);a.click();a.remove();
  }finally{
    btn.disabled=false;btn.textContent=label;
  }
}
$('pdf').onclick=downloadPdf;

function updatePageBar(n,updated){
  const over=maxPages!==null&&n>maxPages;
  top_.className=over?'err':'';
  const suffix=over?` — exceeds ${maxPages}-page limit!`:'';
  const tail=updated?` · Updated ${updated}`:'';
  bar.textContent=`${n} ${n===1?'page':'pages'}${suffix}${tail}`;
}

// ── Status Polling ─────────────────────
async function poll(){
  try{
    const s=await (await fetch('/status',{cache:'no-store'})).json();
    maxPages=s.maxPages;
    pdfStem=s.pdfStem||pdfStem;
    document.title=`${s.main} — LaTeX Live Preview`;
    const sel=$('file');
    const filesKey=JSON.stringify(s.files);
    if(filesKey!==lastFilesKey){
      lastFilesKey=filesKey;
      sel.replaceChildren(...s.files.map(f=>new Option(f,f)));
      if(!s.files.includes(cur))cur=s.files.includes(s.main)?s.main:(s.files[0]||'');
      if(cur){sel.value=cur;await load(cur);}
    }
    if(cur&&!dirty&&s.mtimes[cur]&&s.mtimes[cur]!==mtime)await load(cur);
    if(s.status==='error'){
      top_.className='err';
      bar.innerHTML='Compile error (showing previous PDF)<pre></pre>';
      bar.querySelector('pre').textContent=s.log;
    }else if(s.status==='compiling'){
      top_.className='';
      bar.textContent='Compiling…';
    }else if(s.version!==shown){
      shown=s.version;
      pdf=await pdfjsLib.getDocument('/pdf?v='+s.version).promise;
      await draw();
      updatePageBar(pdf.numPages,new Date().toLocaleTimeString());
    }else if(top_.className==='err'&&pdf&&(maxPages===null||pdf.numPages<=maxPages)){
      updatePageBar(pdf.numPages,'');
    }
  }catch(e){
    top_.className='err';
    bar.textContent='Preview server disconnected';
  }
  setTimeout(poll,700);
}
poll();
</script>
</body>
</html>
"""


def _norm_rel(path):
    p = os.path.realpath(os.path.join(ROOT, path))
    if os.path.commonpath([ROOT, p]) != ROOT:
        raise ValueError(f"Path escapes project directory: {path}")
    return os.path.relpath(p, ROOT)


def editable_files():
    out = []
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if not x.startswith(".")]
        for f in files:
            if f.endswith(EDIT_EXT):
                out.append(os.path.relpath(os.path.join(d, f), ROOT))
    return sorted(out, key=lambda p: (p != MAIN, p))


def safe_path(rel):
    p = os.path.realpath(os.path.join(ROOT, rel))
    if os.path.commonpath([ROOT, p]) != ROOT or not p.endswith(EDIT_EXT):
        return None
    return p


def snapshot():
    out = {}
    pdf_norm = os.path.normpath(PDF_REL)
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if not x.startswith(".")]
        for f in files:
            if not f.endswith(WATCH_EXT):
                continue
            p = os.path.join(d, f)
            if os.path.normpath(os.path.relpath(p, ROOT)) == pdf_norm:
                continue
            out[p] = os.path.getmtime(p)
    return out


def compile_once():
    state["status"] = "compiling"
    if shutil.which("tectonic") is None:
        state.update(
            status="error",
            log="tectonic not found in PATH. Install it from https://tectonic-typesetting.github.io/",
        )
        print(time.strftime("%H:%M:%S"), "ERROR:", state["log"], flush=True)
        return
    r = subprocess.run(
        ["tectonic", "--keep-logs", MAIN],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if r.returncode == 0:
        state.update(status="ok", log="", version=state["version"] + 1)
        print(time.strftime("%H:%M:%S"), "compiled", MAIN, flush=True)
    else:
        lines = [
            l for l in (r.stdout + r.stderr).splitlines()
            if "error" in l.lower() or l.startswith("!")
        ]
        state.update(status="error", log="\n".join(lines[-15:]) or r.stderr[-2000:])
        print(time.strftime("%H:%M:%S"), "ERROR\n" + state["log"], flush=True)


def sync_provenance():
    try:
        for rel in provenance.tracked_files():
            provenance.sync(rel)
    except Exception as e:
        print("provenance sync failed:", e, flush=True)


def watcher():
    last = snapshot()
    sync_provenance()  # Record edits made while the server was stopped as agent.
    compile_once()
    while True:
        time.sleep(0.5)
        now = snapshot()
        if now != last:
            time.sleep(0.2)  # Debounce rapid saves.
            last = snapshot()
            sync_provenance()
            compile_once()


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def reply(self, code, body, ctype="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path in ("/", "/index.html"):
            return self.reply(200, PAGE.encode(), "text/html; charset=utf-8")
        if u.path == "/status":
            files = editable_files()
            mt = {f: os.path.getmtime(os.path.join(ROOT, f)) for f in files}
            stem = os.path.splitext(os.path.basename(PDF_REL))[0]
            return self.reply(
                200,
                dict(
                    state,
                    files=files,
                    mtimes=mt,
                    main=MAIN,
                    pdfStem=stem,
                    maxPages=MAX_PAGES,
                ),
            )
        if u.path == "/src":
            p = safe_path(q.get("file", [""])[0])
            if not p or not os.path.exists(p):
                return self.reply(404, {"error": "not found"})
            with open(p, encoding="utf-8") as fh:
                return self.reply(200, {"text": fh.read(), "mtime": os.path.getmtime(p)})
        if u.path == "/pdf":
            pdf_path = os.path.join(ROOT, PDF_REL)
            if not os.path.exists(pdf_path):
                return self.send_error(404)
            with open(pdf_path, "rb") as fh:
                return self.reply(200, fh.read(), "application/pdf")
        self.send_error(404)

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        origin = self.headers.get("Origin", "")
        if u.path != "/src" or (
            origin and urllib.parse.urlparse(origin).netloc != self.headers.get("Host")
        ):
            return self.send_error(403)
        p = safe_path(q.get("file", [""])[0])
        if not p:
            return self.send_error(403)
        length = int(self.headers.get("Content-Length", 0))
        text = self.rfile.read(length).decode("utf-8")
        with lock, provenance._lock:
            base = float(self.headers.get("X-Base-Mtime", "0") or 0)
            if os.path.exists(p) and "force" not in q and abs(os.path.getmtime(p) - base) > 1e-6:
                return self.reply(409, {"error": "conflict"})
            rel = os.path.relpath(p, ROOT)
            try:
                provenance.sync(rel)                  # Unrecorded external edits -> agent
                provenance.record(rel, text, "user")  # Browser editor saves -> user
            except Exception as e:
                print("provenance record failed:", e, flush=True)
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(text)
            return self.reply(200, {"mtime": os.path.getmtime(p)})

    def log_message(self, *a):
        pass


def main():
    global ROOT, MAIN, PDF_REL, MAX_PAGES
    ap = argparse.ArgumentParser(
        description="Local split-pane LaTeX editor with live PDF preview and authorship provenance."
    )
    ap.add_argument(
        "--dir",
        default=os.getcwd(),
        help="LaTeX project directory (default: current working directory)",
    )
    ap.add_argument(
        "--main",
        default="main.tex",
        help="Main .tex file relative to --dir (default: main.tex)",
    )
    ap.add_argument(
        "--max-pages",
        type=int,
        default=None,
        help="Optional page limit; highlights the status bar when exceeded",
    )
    ap.add_argument(
        "--port",
        type=int,
        default=23630,
        help="Localhost port to serve on (default: 23630)",
    )
    ap.add_argument(
        "--no-open",
        action="store_true",
        help="Do not automatically open the browser",
    )
    args = ap.parse_args()

    ROOT = os.path.realpath(args.dir)
    if not os.path.isdir(ROOT):
        ap.error(f"Directory does not exist: {args.dir}")
    try:
        MAIN = _norm_rel(args.main)
    except ValueError as e:
        ap.error(str(e))
    PDF_REL = os.path.splitext(MAIN)[0] + ".pdf"
    MAX_PAGES = args.max_pages
    provenance.set_root(ROOT)

    threading.Thread(target=watcher, daemon=True).start()
    url = f"http://127.0.0.1:{args.port}"
    print(f"LaTeX Live Preview: {url} (dir={ROOT}, main={MAIN})", flush=True)
    if not args.no_open:
        webbrowser.open(url)
    http.server.ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
