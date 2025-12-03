#!/usr/bin/env python3
"""
CYBER TOOLKIT v4 - DOUBLE-CLICK .EXE
Features: Password Gen + Strength | Port Scanner | WHOIS + DNS
Double-click → opens in browser automatically
"""

import threading
import webbrowser
import time
from flask import Flask, render_template_string, request, jsonify
import secrets
import string
import zxcvbn
import socket
from concurrent.futures import ThreadPoolExecutor
import dns.resolver
import requests

app = Flask(__name__)

# ======================
# FULL HTML TEMPLATE (YOUR EXACT DESIGN)
# ======================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cybersecurity Learning Toolkit</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    fontFamily: { sans: ['Inter', 'sans-serif'] },
                    colors: {
                        'primary-dark': '#1e293b',
                        'secondary-dark': '#334155',
                        'accent-green': '#10b981',
                        'accent-red': '#ef4444',
                        'text-light': '#f8fafc',
                    }
                }
            }
        }
    </script>
    <style>
        body { background-color: #0f172a; font-family: 'Inter', sans-serif; }
        .container-card {
            background-color: #1e293b; color: #f8fafc; border-radius: 12px;
            box-shadow: 0 10px 15px rgba(0, 0, 0, 0.2); padding: 3rem;
            max-width: 900px; width: 95%; margin: 2rem auto; min-height: 70vh;
        }
        .tool-button {
            transition: all 0.2s ease; box-shadow: 0 4px #047857;
        }
        .tool-button:hover { transform: translateY(-2px); box-shadow: 0 6px #047857; }
        .tool-button.active { background-color: #059669; transform: translateY(0); box-shadow: none; }
        .input-field {
            background-color: #334155; border: 1px solid #475569; color: #f8fadfc;
            border-radius: 8px; padding: 0.75rem 1rem; transition: border-color 0.2s;
        }
        .input-field:focus { border-color: #10b981; outline: none; }
    </style>
</head>
<body>
    <header class="text-center py-8">
        <h1 class="text-3xl font-extrabold text-white tracking-wider">Cybersecurity Learning Toolkit</h1>
    </header>

    <div class="flex flex-wrap justify-center space-x-2 md:space-x-4 mb-8 px-4">
        <button onclick="showTool('pass-generator')" class="tool-button px-4 py-2 bg-accent-green text-white font-semibold rounded-lg active">Pass Generator</button>
        <button onclick="showTool('pass-strength')" class="tool-button px-4 py-2 bg-accent-green text-white font-semibold rounded-lg">Pass Strength</button>
        <button onclick="showTool('whois-dns')" class="tool-button px-4 py-2 bg-accent-green text-white font-semibold rounded-lg">WHOIS & DNS</button>
        <button onclick="showTool('port-scan')" class="tool-button px-4 py-2 bg-accent-green text-white font-semibold rounded-lg">Port Scan</button>
    </div>

    <div class="container-card">
        <div id="tool-container"></div>
    </div>

    <script>
        const toolContent = {
            'pass-generator': `
                <h2 class="text-3xl font-bold mb-4 text-accent-green">Password Generator</h2>
                <p class="mb-6 text-gray-300">Generate a strong, random password.</p>
                <div class="space-y-4">
                    <label class="block">
                        <span class="text-sm font-medium">Length:</span>
                        <input type="number" id="pg-length" value="16" min="8" max="64" class="input-field w-full mt-1">
                    </label>
                    <div class="flex flex-wrap gap-4">
                        <label class="flex items-center space-x-2"><input type="checkbox" id="pg-upper" checked class="h-4 w-4 text-accent-green rounded"> <span class="text-sm">Uppercase</span></label>
                        <label class="flex items-center space-x-2"><input type="checkbox" id="pg-lower" checked class="h-4 w-4 text-accent-green rounded"> <span class="text-sm">Lowercase</span></label>
                        <label class="flex items-center space-x-2"><input type="checkbox" id="pg-numbers" checked class="h-4 w-4 text-accent-green rounded"> <span class="text-sm">Numbers</span></label>
                        <label class="flex items-center space-x-2"><input type="checkbox" id="pg-symbols" checked class="h-4 w-4 text-accent-green rounded"> <span class="text-sm">Symbols</span></label>
                    </div>
                    <button onclick="generatePassword()" class="w-full py-3 bg-accent-green text-white font-bold rounded-lg hover:bg-green-600 transition">Generate</button>
                    <div id="pg-output" class="p-4 mt-4 bg-secondary-dark border border-gray-600 rounded-lg text-lg break-all font-mono">
                        <span class="text-gray-400">Click Generate...</span>
                    </div>
                    <button onclick="copyToClipboard('pg-output')" class="w-full py-2 bg-blue-600 text-white font-semibold rounded-lg hover:bg-blue-700">Copy</button>
                </div>
            `,
            'pass-strength': `
                <h2 class="text-3xl font-bold mb-4 text-accent-green">Password Strength Checker</h2>
                <p class="mb-6 text-gray-300">Test crack time with zxcvbn.</p>
                <label class="block mb-4">
                    <span class="text-sm font-medium">Enter Password:</span>
                    <input type="password" id="ps-input" oninput="checkStrength(this.value)" class="input-field w-full mt-1">
                </label>
                <div id="ps-bar" class="w-full h-3 bg-gray-600 rounded-full mb-2 overflow-hidden">
                    <div id="ps-progress" class="h-full rounded-full transition-all duration-500" style="width: 0%; background-color: #ef4444;"></div>
                </div>
                <div id="ps-output" class="p-4 bg-secondary-dark border border-gray-600 rounded-lg space-y-1 text-sm"></div>
            `,
            'whois-dns': `
                <h2 class="text-3xl font-bold mb-4 text-accent-green">WHOIS & DNS Lookup</h2>
                <p class="mb-6 text-gray-300">Real public data (no API key).</p>
                <label class="block">
                    <span class="text-sm font-medium">Domain:</span>
                    <input type="text" id="wd-domain" placeholder="google.com" class="input-field w-full mt-1">
                </label>
                <button onclick="lookupDomain()" class="w-full py-3 bg-accent-green text-white font-bold rounded-lg hover:bg-green-600">Lookup</button>
                <div id="wd-result" class="mt-6 p-4 bg-secondary-dark rounded-lg text-sm font-mono text-gray-300"></div>
            `,
            'port-scan': `
                <h2 class="text-3xl font-bold mb-4 text-accent-green">Port Scanner</h2>
                <p class="mb-6 text-gray-300">Scan common ports (like nmap).</p>
                <label class="block">
                    <span class="text-sm font-medium">Target:</span>
                    <input type="text" id="ps-target" value="scanme.nmap.org" class="input-field w-full mt-1">
                </label>
                <button onclick="scanPorts()" class="w-full py-3 bg-accent-green text-white font-bold rounded-lg hover:bg-green-600">Scan</button>
                <div id="ps-result" class="mt-6 p-4 bg-secondary-dark rounded-lg text-sm font-mono text-gray-300"></div>
            `
        };

        let currentTool = 'pass-generator';
        window.showTool = (tool) => {
            currentTool = tool;
            document.getElementById('tool-container').innerHTML = toolContent[tool];
            document.querySelectorAll('.tool-button').forEach(b => {
                b.className = b.className.replace(/ active| bg-emerald-600/g, '') + ' bg-accent-green';
                if (b.getAttribute('onclick').includes(tool)) {
                    b.className += ' active bg-emerald-600';
                }
            });
            if (tool === 'pass-strength') checkStrength('');
        };

        window.generatePassword = async () => {
            const len = document.getElementById('pg-length').value;
            const opts = {
                upper: document.getElementById('pg-upper').checked,
                lower: document.getElementById('pg-lower').checked,
                numbers: document.getElementById('pg-numbers').checked,
                symbols: document.getElementById('pg-symbols').checked
            };
            const res = await fetch('/api/password/generate', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({length: parseInt(len), ...opts})
            });
            const data = await res.json();
            document.getElementById('pg-output').textContent = data.password;
        };

        window.checkStrength = async (pwd) => {
            if (!pwd) {
                document.getElementById('ps-output').innerHTML = '<p class="text-gray-400">Enter a password...</p>';
                return;
            }
            const res = await fetch('/api/password/strength', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({password: pwd})
            });
            const d = await res.json();
            const bar = document.getElementById('ps-progress');
            const colors = ['#ef4444', '#f97316', '#fbbf24', '#22c55e', '#10b981'];
            bar.style.width = (d.score * 25) + '%';
            bar.style.backgroundColor = colors[d.score];
            document.getElementById('ps-output').innerHTML = `
                <p><strong>Strength:</strong> <span style="color:${colors[d.score]}">${d.strength}</span></p>
                <p><strong>Crack Time:</strong> ${d.crack_time}</p>
                <p><strong>Suggestions:</strong> ${d.feedback.join('<br>')}</p>
            `;
        };

        window.scanPorts = async () => {
            const target = document.getElementById('ps-target').value.trim();
            if (!target) return alert('Enter a target');
            const resultDiv = document.getElementById('ps-result');
            resultDiv.innerHTML = 'Scanning...';
            const res = await fetch('/api/scan', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({target})
            });
            const data = await res.json();
            resultDiv.innerHTML = data.open.length
                ? data.open.map(p => `${p.port}/tcp open ${p.service}`).join('<br>')
                : 'No open ports found.';
        };

        window.lookupDomain = async () => {
            const domain = document.getElementById('wd-domain').value.trim();
            if (!domain || !domain.includes('.')) return alert('Enter valid domain');
            const div = document.getElementById('wd-result');
            div.innerHTML = 'Looking up...';
            const res = await fetch('/api/lookup', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({domain})
            });
            const data = await res.json();
            let html = '<pre>';
            for (const [k, v] of Object.entries(data.dns)) if (v.length) html += `${k}: ${v.join(', ')}\\n`;
            html += '\\nWHOIS:\\n';
            for (const [k, v] of Object.entries(data.whois)) if (v) html += `${k}: ${v}\\n`;
            div.innerHTML = html + '</pre>';
        };

        window.copyToClipboard = (id) => {
            const text = document.getElementById(id).textContent;
            navigator.clipboard.writeText(text).then(() => alert('Copied to clipboard!'));
        };

        document.addEventListener('DOMContentLoaded', () => showTool('pass-generator'));
    </script>
</body>
</html>
"""

# ======================
# FLASK ROUTES
# ======================
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/password/generate', methods=['POST'])
def gen_password():
    data = request.json
    length = max(8, min(64, data.get('length', 16)))
    alphabet = ''
    if data.get('upper', True): alphabet += string.ascii_uppercase
    if data.get('lower', True): alphabet += string.ascii_lowercase
    if data.get('numbers', True): alphabet += string.digits
    if data.get('symbols', True): alphabet += "!@#$%^&*()_+-=[]{}|;:,.<>?"
    if not alphabet: alphabet = string.ascii_letters
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return jsonify({'password': password})

@app.route('/api/password/strength', methods=['POST'])
def check_strength():
    pwd = request.json.get('password', '')
    if not pwd:
        return jsonify({'score': 0, 'strength': 'N/A', 'crack_time': 'N/A', 'feedback': []})
    result = zxcvbn.zxcvbn(pwd)
    score = result['score']
    strength = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong'][score]
    return jsonify({
        'score': score,
        'strength': strength,
        'crack_time': result['crack_times_display']['offline_slow_hashing_1e4_per_second'],
        'feedback': result['feedback']['suggestions'] or ['Good password!']
    })

@app.route('/api/scan', methods=['POST'])
def port_scan():
    target = request.json.get('target', '').strip()
    if not target:
        return jsonify({'open': []})
    try:
        ip = socket.gethostbyname(target)
    except:
        return jsonify({'open': []})
    
    ports = [21, 22, 23, 25, 53, 80, 110, 443, 445, 3389, 8080]
    open_ports = []
    
    def scan(p):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                if s.connect_ex((ip, p)) == 0:
                    service = socket.getservbyport(p, 'tcp') if p < 1025 else 'unknown'
                    open_ports.append({'port': p, 'service': service})
        except:
            pass
    
    with ThreadPoolExecutor(max_workers=50) as pool:
        list(pool.map(scan, ports))
    
    return jsonify({'open': sorted(open_ports, key=lambda x: x['port'])})

@app.route('/api/lookup', methods=['POST'])
def lookup():
    domain = request.json.get('domain', '').lower().strip()
    if not domain or '.' not in domain:
        return jsonify({'dns': {}, 'whois': {}})
    
    result = {'dns': {}, 'whois': {}}
    
    resolver = dns.resolver.Resolver()
    for t in ['A', 'AAAA', 'MX', 'NS']:
        try:
            ans = resolver.resolve(domain, t, raise_on_no_answer=False)
            result['dns'][t] = [str(r) for r in ans]
        except:
            result['dns'][t] = []
    
    try:
        r = requests.get(f"http://whoisjson.com/api/v1/whois/{domain}", timeout=10)
        if r.status_code == 200:
            w = r.json()
            result['whois'] = {
                'Registrar': w.get('registrar'),
                'Created': w.get('creation_date'),
                'Expires': w.get('expiry_date'),
                'Name Servers': ', '.join(w.get('name_servers', [])) if w.get('name_servers') else None
            }
    except:
        pass
    
    return jsonify(result)

# ======================
# AUTO-OPEN BROWSER
# ======================
def open_browser():
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:5000")

if __name__ == '__main__':
    print("Starting Cyber Toolkit... Opening in browser...")
    threading.Thread(target=open_browser, daemon=True).start()
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)