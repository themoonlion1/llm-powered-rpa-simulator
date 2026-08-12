from flask import Flask,render_template_string,request,jsonify
import database
app=Flask(__name__)
command_queue=None
PAGE='''<!doctype html><html><head><meta charset="utf-8"><title>RPA Agent Control Center</title><style>
body{margin:0;background:#0e1424;color:#eef2ff;font:15px Segoe UI,Arial}main{max-width:1050px;margin:40px auto;padding:0 20px}h1{font-size:32px}p{color:#aab5cc}.card{background:#151e33;border:1px solid #293653;border-radius:14px;padding:20px;margin:18px 0}textarea{width:100%;height:90px;box-sizing:border-box;background:#0b1020;color:#fff;border:1px solid #33415f;border-radius:10px;padding:12px;font-size:15px}button{margin-top:12px;background:#4f7cff;color:#fff;border:0;border-radius:9px;padding:11px 20px;font-weight:700;cursor:pointer}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:9px;border-bottom:1px solid #293653;font-size:13px}#status{margin-top:12px;color:#9fc1ff}</style></head><body><main><h1>LLM RPA Simulator</h1><p>Local AI computer-use laboratory • Ollama + Vision + Robot + Virtual Desktop</p><div class="card"><h2>Run a task</h2><textarea id="task" placeholder="Try: Add 12 and 7, then put the answer in Notepad."></textarea><br><button onclick="runTask()">Run Robot</button><div id="status"></div></div><div class="card"><h2>Execution log</h2><table id="logs"><tr><th>Time</th><th>Action</th><th>Status</th><th>Details</th></tr></table></div></main><script>
async function runTask(){let t=document.getElementById('task').value.trim();if(!t)return;document.getElementById('status').textContent='Task queued…';let r=await fetch('/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({task:t})});let d=await r.json();document.getElementById('status').textContent=d.message;document.getElementById('task').value='';}
async function logs(){let r=await fetch('/logs');let rows=await r.json();let t=document.getElementById('logs');t.innerHTML='<tr><th>Time</th><th>Action</th><th>Status</th><th>Details</th></tr>'+rows.map(x=>`<tr><td>${x[1]}</td><td>${x[2]}</td><td>${x[3]}</td><td>${x[4]}</td></tr>`).join('');}setInterval(logs,1500);logs();</script></body></html>'''

@app.get('/')
def index():return render_template_string(PAGE)
@app.post('/start')
def start():
    task=(request.json or {}).get('task','').strip()
    if not task:return jsonify(message='Task cannot be empty'),400
    if command_queue is None:return jsonify(message='Desktop engine is not running'),503
    command_queue.put(task);return jsonify(message='Task queued for the robot.')
@app.get('/logs')
def logs():return jsonify(database.get_logs(50))

def start_flask_in_thread(q):
    global command_queue;command_queue=q;database.init_db()
    import threading
    threading.Thread(target=lambda:app.run(host='127.0.0.1',port=5000,debug=False,use_reloader=False),daemon=True).start()
