import json
import os
import shutil
import subprocess
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 8080

HTML = """<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>RPi & Ollama Monitor</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 20px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; max-width: 900px; margin: auto; }
    .card { background: #1e293b; border-radius: 12px; padding: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
    h1 { text-align: center; font-size: 1.5rem; margin-bottom: 24px; }
    .label { color: #94a3b8; font-size: 0.9rem; }
    .value { font-size: 1.8rem; font-weight: bold; margin-top: 8px; }
    .ok { color: #4ade80; } .err { color: #f87171; }
    ul { padding-left: 18px; margin: 8px 0 0; }
  </style>
</head>
<body>
  <h1>Raspberry Pi & Ollama Monitor</h1>
  <div class="grid">
    <div class="card"><div class="label">Temperatura CPU</div><div class="value" id="temp">-- °C</div></div>
    <div class="card"><div class="label">Obciążenie CPU (1 min)</div><div class="value" id="cpu">--</div></div>
    <div class="card"><div class="label">Pamięć RAM</div><div class="value" id="ram">-- / -- GB</div></div>
    <div class="card"><div class="label">Dysk (/)</div><div class="value" id="disk">-- %</div></div>
    <div class="card"><div class="label">Usługa Ollama</div><div class="value" id="ollama">--</div></div>
    <div class="card"><div class="label">Usługa ydotoold</div><div class="value" id="ydotool">--</div></div>
    <div class="card"><div class="label">Zainstalowane modele</div><ul id="models"><li>Ładowanie...</li></ul></div>
  </div>
  <script>
    async function refresh() {
      const res = await fetch('/api/stats');
      const d = await res.json();
      document.getElementById('temp').textContent = (d.cpu_temp ?? '--') + ' °C';
      document.getElementById('cpu').textContent = d.cpu_load;
      document.getElementById('ram').textContent = `${d.ram_used_gb} / ${d.ram_total_gb} GB (${d.ram_percent}%)`;
      document.getElementById('disk').textContent = d.disk_percent + ' %';
      const ol = document.getElementById('ollama');
      ol.textContent = d.ollama_active ? 'Aktywna' : 'Wyłączona';
      ol.className = 'value ' + (d.ollama_active ? 'ok' : 'err');
      const yd = document.getElementById('ydotool');
      yd.textContent = d.ydotoold_active ? 'Aktywna' : 'Wyłączona';
      yd.className = 'value ' + (d.ydotoold_active ? 'ok' : 'err');
      document.getElementById('models').innerHTML = d.models.length
        ? d.models.map(m => `<li>${m}</li>`).join('')
        : '<li>Brak pobranych modeli</li>';
    }
    refresh();
    setInterval(refresh, 2000);
  </script>
</body>
</html>"""


def get_cpu_temp():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
            return round(int(f.read().strip()) / 1000.0, 1)
    except Exception:
        return None


def get_ram_info():
    info = {}
    with open("/proc/meminfo", "r") as f:
        for line in f:
            parts = line.split()
            info[parts[0].rstrip(":")] = int(parts[1])
    total_gb = info["MemTotal"] / (1024**2)
    avail_gb = info["MemAvailable"] / (1024**2)
    used_gb = total_gb - avail_gb
    percent = round((used_gb / total_gb) * 100, 1)
    return round(used_gb, 2), round(total_gb, 2), percent


def check_service(service_name, user_service=False):
    cmd = ["systemctl"]
    if user_service:
        cmd.append("--user")
    cmd.extend(["is-active", service_name])
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.stdout.strip() == "active"


def get_ollama_models():
    try:
        req = urllib.request.urlopen("http://127.0.0", timeout=1)
        data = json.loads(req.read().decode())
        return [m["name"] for m in data.get("models", [])]
    except Exception:
        return []


def get_stats():
    ram_used, ram_total, ram_pct = get_ram_info()
    disk = shutil.disk_usage("/")
    load_1m = round(os.getloadavg()[0], 2)
    return {
        "cpu_load": load_1m,
        "cpu_temp": get_cpu_temp(),
        "ram_used_gb": ram_used,
        "ram_total_gb": ram_total,
        "ram_percent": ram_pct,
        "disk_percent": round((disk.used / disk.total) * 100, 1),
        "ollama_active": check_service("ollama", user_service=False),
        "ydotoold_active": check_service("ydotoold", user_service=True),
        "models": get_ollama_models(),
    }


class MonitorHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/stats":
            payload = json.dumps(get_stats()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(payload)
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML.encode("utf-8"))

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    print(f"Panel działa pod adresem: http://0.0.0:{PORT}")
    HTTPServer(("0.0.0.0", PORT), MonitorHandler).serve_forever()
