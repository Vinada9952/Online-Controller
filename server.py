from flask import Flask
from flask import request, jsonify

app = Flask(__name__)

command = 0

@app.route('/getcommand', methods=['GET'])
def getCommand():
    global command
    tmp = command
    command = 0
    # return a JSON object to avoid TypeError
    return jsonify(command=tmp)

@app.route('/', methods=['GET'])
def home():
    return """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Control Panel — Glow FX</title>

<style>
  :root{
    --bg: #0d1121;
    --btn-size: 100px;
    --btn-sm: 75px;

    --red: #ff3b3b;
    --red-glow: 0 0 20px rgba(255,50,50,0.8), 0 0 35px rgba(255,50,50,0.4);
    --purple: #b353ff;
    --purple-glow: 0 0 20px rgba(179,83,255,0.75), 0 0 35px rgba(179,83,255,0.45);
    --blue-glow: 0 0 18px rgba(100,160,255,0.7);
  }

  body{
    margin:0;
    height:100vh;
    display:flex;
    align-items:center;
    justify-content:center;
    background: radial-gradient(circle at 50% 120%, #16203a, #0d1121 70%);
    color:white;
    font-family: "Segoe UI", sans-serif;
  }

  /* main grid */
  .panel {
    display:grid;
    grid-template-columns: 1fr 1fr 1fr;
    grid-template-rows: 1fr 1fr 1fr;
    gap: 25px;
    padding: 40px;
    background: rgba(255,255,255,0.03);
    border-radius:20px;
    backdrop-filter: blur(8px);
    border:1px solid rgba(255,255,255,0.06);
    box-shadow: 0 0 40px rgba(0,0,0,0.45);
    position:relative;
  }

  .btn {
    width:var(--btn-size);
    height:var(--btn-size);
    display:flex;
    align-items:center;
    justify-content:center;
    border-radius:50%;
    border:3px solid rgba(255,255,255,0.25);
    background: rgba(255,255,255,0.05);
    font-size:20px;
    color:white;
    cursor:pointer;
    user-select:none;
    transition:0.18s ease-out;
    position:relative;
  }

  .btn.small {
    width:var(--btn-sm);
    height:var(--btn-sm);
    font-size:32px;
    box-shadow: var(--blue-glow);
  }

  .btn:active {
    transform: scale(0.85);
    filter: brightness(1.3);
  }

  /* FIRE red */
  .fire {
    background: var(--red);
    border-color: rgba(255,120,120,0.9);
    box-shadow: var(--red-glow);
  }

  /* FIRE ALL purple */
  .fire-all {
    background: var(--purple);
    border-color: rgba(220,150,255,0.9);
    box-shadow: var(--purple-glow);
  }

  .fire-all { grid-column:1; grid-row:1; }
  .fire     { grid-column:3; grid-row:1; }

  .up    { grid-column:2; grid-row:1; justify-self:center; }
  .left  { grid-column:1; grid-row:2; justify-self:center; }
  .right { grid-column:3; grid-row:2; justify-self:center; }
  .down  { grid-column:2; grid-row:3; justify-self:center; }

</style>
</head>

<body>

<div class="panel">

  <button class="btn fire-all" data-action="FIRE ALL" data-id="22">FIRE ALL</button>
  <button class="btn fire" data-action="FIRE" data-id="28">FIRE</button>

  <button class="btn small up" data-action="UP" data-id="24">↑</button>
  <button class="btn small left" data-action="LEFT" data-id="8">←</button>
  <button class="btn small right" data-action="RIGHT" data-id="90">→</button>
  <button class="btn small down" data-action="DOWN" data-id="82">↓</button>

</div>

<script>
// Replace with your own server URL
const SERVER_URL = 'http://192.168.0.110:9952/setcommand';
// const SERVER_URL = 'https://your-server.example.com/setcommand';

document.addEventListener("click", e=>{
    const btn = e.target.closest(".btn");
    if(!btn) return;

    const id = btn.dataset.id;
    console.log("Button pressed:", btn.dataset.action, "id =", id);

    // Light pulse animation
    btn.animate([
        { transform: "scale(1)", filter:"brightness(1)" },
        { transform: "scale(0.8)", filter:"brightness(1.4)" },
        { transform: "scale(1)", filter:"brightness(1)" }
    ], { duration: 220, easing: "ease-out" });

    const payload = { command: Number(id) };

    if (!SERVER_URL || SERVER_URL === '<PUT_SERVER_URL_HERE>') {
        console.warn('SERVER_URL not configured. Payload:', payload);
        return;
    }

    fetch(SERVER_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
    })
    .then(async res => {
        if (!res.ok) {
            const text = await res.text().catch(()=>'<no body>');
            throw new Error(`HTTP ${res.status}: ${text}`);
        }
        return res.json().catch(()=>null);
    })
    .then(data => console.log('Server reply:', data))
    .catch(err => console.error('Error sending command:', err));
});
</script>

</body>
</html>

"""

@app.route('/setcommand', methods=["GET", "POST"])
def setCommand():
    global command

    if request.method == "POST":
        try:
            data = request.get_json(force=True)
            command = int(data["command"])
            print(command)
            print("double:", command * 2)
        except Exception as e:
            print("JSON error:", e)
            return jsonify(error="invalid JSON"), 400

    return jsonify(command=command)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9952)
