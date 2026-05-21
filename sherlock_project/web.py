#! /usr/bin/env python3
# Copyright (c) 2024-2026 RE3CON
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
#
# This file is part of RE3CON/sherlock.


"""
Sherlock: Optional Web UI

A lightweight Flask wrapper around the Sherlock CLI that streams scan progress
to the browser. Three display modes surface feedback at different levels of
detail so users see continuous progress instead of waiting in silence for a
full scan to complete.

Run with:
    python -m sherlock_project.web

Requires Flask (not a core dependency):
    pip install flask
"""

import os
import re
import subprocess
import sys
from typing import Iterator

try:
    from flask import Flask, Response, render_template_string, request
except ImportError:
    print("Flask is required to run the Sherlock web UI.")
    print("Install it with: pip install flask")
    sys.exit(1)


DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5000
SCAN_TIMEOUT_SECONDS = 10
USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.\-]{1,64}$")

PAGE_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Sherlock</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;800;900&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Fira+Code:wght@400;500&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg-color: #060913;
      --bg-gradient: radial-gradient(circle at 0% 0%, rgba(99, 102, 241, 0.15) 0%, transparent 50%),
                     radial-gradient(circle at 100% 100%, rgba(6, 182, 212, 0.12) 0%, transparent 50%),
                     #060913;
      --card-bg: rgba(13, 20, 38, 0.6);
      --card-bg-hover: rgba(18, 28, 51, 0.75);
      --border-color: rgba(255, 255, 255, 0.08);
      --border-color-focus: rgba(99, 102, 241, 0.5);
      --text-primary: #f8fafc;
      --text-secondary: #94a3b8;
      --text-muted: #64748b;
      
      --color-primary: #6366f1;
      --color-primary-glow: rgba(99, 102, 241, 0.35);
      --color-secondary: #06b6d4;
      --color-secondary-glow: rgba(6, 182, 212, 0.35);
      --color-success: #10b981;
      --color-success-glow: rgba(16, 185, 129, 0.2);
      --color-warning: #f59e0b;
      --color-warning-glow: rgba(245, 158, 11, 0.2);
      --color-danger: #ef4444;
      --color-danger-glow: rgba(239, 68, 68, 0.2);
      
      --transition-base: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
      --transition-bounce: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
      --border-radius-lg: 20px;
      --border-radius-md: 12px;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      scrollbar-width: thin;
      scrollbar-color: rgba(255, 255, 255, 0.15) transparent;
    }

    *::-webkit-scrollbar {
      width: 6px;
      height: 6px;
    }
    *::-webkit-scrollbar-track {
      background: transparent;
    }
    *::-webkit-scrollbar-thumb {
      background-color: rgba(255, 255, 255, 0.12);
      border-radius: 20px;
    }

    body {
      font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      background: var(--bg-gradient);
      color: var(--text-primary);
      min-height: 100vh;
      display: flex;
      justify-content: center;
      align-items: flex-start;
      overflow-x: hidden;
    }

    .container {
      width: 100%;
      max-width: 900px;
      padding: 60px 20px;
      display: flex;
      flex-direction: column;
      gap: 32px;
    }

    /* Header styling */
    .header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid var(--border-color);
      padding-bottom: 24px;
      gap: 16px;
    }

    .brand-container {
      display: flex;
      align-items: center;
      gap: 16px;
    }

    .brand-icon {
      background: linear-gradient(135deg, var(--color-primary), var(--color-secondary));
      width: 48px;
      height: 48px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 0 20px var(--color-primary-glow);
      flex-shrink: 0;
    }

    .brand-info h1 {
      font-family: 'Outfit', sans-serif;
      font-weight: 800;
      font-size: 2.2rem;
      letter-spacing: -0.02em;
      background: linear-gradient(135deg, #ffffff, #a5b4fc);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      line-height: 1.2;
    }

    .sub {
      color: var(--text-secondary);
      font-size: 0.95rem;
      margin-top: 2px;
    }

    /* Lang switcher */
    .lang {
      display: inline-flex;
      background: rgba(13, 20, 38, 0.4);
      border: 1px solid var(--border-color);
      border-radius: var(--border-radius-md);
      padding: 3px;
      backdrop-filter: blur(8px);
    }

    .lang input {
      display: none;
    }

    .lang label {
      padding: 6px 12px;
      font-size: 0.75rem;
      font-weight: 700;
      color: var(--text-secondary);
      cursor: pointer;
      border-radius: 8px;
      transition: var(--transition-base);
      user-select: none;
    }

    .lang input:checked + label {
      background: linear-gradient(135deg, var(--color-primary), #4f46e5);
      color: #ffffff;
      box-shadow: 0 2px 8px var(--color-primary-glow);
    }

    .lang label:hover {
      color: var(--text-primary);
    }

    /* Search Box Form */
    .search-box {
      display: flex;
      gap: 12px;
      position: relative;
      background: var(--card-bg);
      border: 1px solid var(--border-color);
      border-radius: var(--border-radius-md);
      padding: 8px;
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
      transition: var(--transition-base);
    }

    .search-box:focus-within {
      border-color: var(--border-color-focus);
      box-shadow: 0 10px 30px rgba(99, 102, 241, 0.15);
    }

    .search-box input {
      flex: 1;
      padding: 12px 16px;
      border: none;
      background: transparent;
      color: var(--text-primary);
      font-size: 1.05rem;
      font-family: inherit;
    }

    .search-box input:focus {
      outline: none;
    }

    .search-box button {
      padding: 12px 28px;
      border-radius: 10px;
      border: none;
      background: linear-gradient(135deg, var(--color-primary), #4f46e5);
      color: #ffffff;
      font-weight: 700;
      font-size: 1rem;
      cursor: pointer;
      box-shadow: 0 4px 15px var(--color-primary-glow);
      transition: var(--transition-base);
      font-family: inherit;
    }

    .search-box button:hover {
      background: linear-gradient(135deg, #818cf8, #4f46e5);
      box-shadow: 0 6px 20px rgba(99, 102, 241, 0.5);
      transform: translateY(-1px);
    }

    .search-box button:active {
      transform: translateY(0);
    }

    .search-box button:disabled {
      opacity: 0.5;
      cursor: not-allowed;
      transform: none;
      box-shadow: none;
    }

    /* Toolbar styling */
    .toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }

    .toolbar-left {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .toolbar-label {
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-muted);
    }

    /* Segmented controller */
    .segmented {
      display: inline-flex;
      background: rgba(13, 20, 38, 0.4);
      border: 1px solid var(--border-color);
      border-radius: var(--border-radius-md);
      padding: 3px;
      backdrop-filter: blur(8px);
    }

    .segmented input {
      display: none;
    }

    .segmented label {
      padding: 8px 16px;
      font-size: 0.85rem;
      font-weight: 600;
      color: var(--text-secondary);
      cursor: pointer;
      border-radius: 8px;
      transition: var(--transition-base);
      user-select: none;
    }

    .segmented input:checked + label {
      background: linear-gradient(135deg, var(--color-primary), #4f46e5);
      color: #ffffff;
      box-shadow: 0 2px 8px var(--color-primary-glow);
    }

    .segmented label:hover {
      color: var(--text-primary);
    }

    /* Stats display styling */
    .stats {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .stat-badge {
      display: flex;
      align-items: center;
      gap: 8px;
      background: var(--card-bg);
      border: 1px solid var(--border-color);
      padding: 6px 14px;
      border-radius: 20px;
      font-size: 0.8rem;
      font-weight: 600;
    }

    .stat-badge .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
    }

    .stat-badge .num {
      font-family: 'Outfit', sans-serif;
      font-weight: 700;
      font-size: 0.95rem;
    }

    .stat-badge .label {
      color: var(--text-secondary);
      text-transform: lowercase;
    }

    .stat-found {
      border-color: rgba(16, 185, 129, 0.2);
    }
    .stat-found .dot {
      background: var(--color-success);
      box-shadow: 0 0 8px var(--color-success-glow);
    }
    .stat-found .num {
      color: var(--color-success);
    }

    .stat-miss {
      border-color: rgba(239, 68, 68, 0.2);
    }
    .stat-miss .dot {
      background: var(--color-danger);
      box-shadow: 0 0 8px var(--color-danger-glow);
    }
    .stat-miss .num {
      color: var(--color-danger);
    }

    /* Output console terminal styling */
    .output-container {
      background: var(--card-bg);
      border: 1px solid var(--border-color);
      border-radius: var(--border-radius-md);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2);
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }

    .output-header {
      background: rgba(8, 12, 24, 0.4);
      border-bottom: 1px solid var(--border-color);
      padding: 12px 16px;
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .terminal-dots {
      display: flex;
      gap: 6px;
    }

    .terminal-dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
    }

    .dot-red { background: #ef4444; }
    .dot-yellow { background: #f59e0b; }
    .dot-green { background: #10b981; }

    .terminal-title {
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-muted);
    }

    .output {
      padding: 20px;
      min-height: 200px;
      max-height: 480px;
      overflow: auto;
      font-family: 'Fira Code', ui-monospace, monospace;
      font-size: 0.85rem;
      line-height: 1.6;
      white-space: pre-wrap;
      word-break: break-all;
      color: var(--text-secondary);
    }

    .hit {
      color: var(--text-primary);
      background: rgba(16, 185, 129, 0.04);
      border: 1px solid rgba(16, 185, 129, 0.1);
      padding: 8px 12px;
      border-radius: 6px;
      margin-bottom: 8px;
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 4px;
      animation: slideIn 0.25s ease-out;
    }

    .hit a {
      color: var(--color-secondary);
      text-decoration: none;
      font-weight: 600;
      transition: var(--transition-base);
    }

    .hit a:hover {
      color: var(--text-primary);
      text-shadow: 0 0 8px var(--color-secondary-glow);
      text-decoration: underline;
    }

    .miss {
      color: var(--text-muted);
      padding: 4px 12px;
      margin-bottom: 4px;
      font-size: 0.8rem;
    }

    .info {
      color: var(--color-primary);
      padding: 4px 12px;
      margin-bottom: 4px;
      font-weight: 500;
    }

    .dash-miss {
      color: var(--color-danger);
      font-weight: bold;
      opacity: 0.6;
      display: inline-block;
      width: 12px;
      text-align: center;
      animation: pulse 1s infinite alternate;
    }

    .visual {
      background: rgba(255, 255, 255, 0.02);
      border: 1px dashed var(--border-color);
      padding: 12px;
      border-radius: 6px;
      margin-bottom: 8px;
      display: flex;
      flex-wrap: wrap;
      gap: 2px;
    }

    .placeholder {
      color: var(--text-muted);
      font-style: italic;
      display: block;
      text-align: center;
      padding: 40px 0;
    }

    @keyframes slideIn {
      from { opacity: 0; transform: translateY(4px); }
      to { opacity: 1; transform: translateY(0); }
    }

    @keyframes pulse {
      from { opacity: 0.4; }
      to { opacity: 0.8; }
    }

    /* Responsive adjustments */
    @media (max-width: 600px) {
      .header {
        flex-direction: column;
        align-items: flex-start;
      }
      .lang {
        align-self: flex-end;
      }
      .toolbar {
        flex-direction: column;
        align-items: stretch;
      }
      .toolbar-left {
        flex-direction: column;
        align-items: flex-start;
        gap: 8px;
      }
      .segmented {
        width: 100%;
        display: flex;
      }
      .segmented label {
        flex: 1;
        text-align: center;
      }
      .stats {
        justify-content: space-between;
      }
      .stat-badge {
        flex: 1;
        justify-content: center;
      }
      .search-box {
        flex-direction: column;
        background: transparent;
        border: none;
        padding: 0;
        box-shadow: none;
      }
      .search-box input {
        background: var(--card-bg);
        border: 1px solid var(--border-color);
        border-radius: var(--border-radius-md);
        padding: 14px 16px;
        margin-bottom: 8px;
      }
      .search-box button {
        width: 100%;
        padding: 14px;
      }
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="brand-container">
        <div class="brand-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
          </svg>
        </div>
        <div class="brand-info">
          <h1>Sherlock</h1>
          <p class="sub" data-i18n="subtitle"></p>
        </div>
      </div>
      <div class="lang" role="radiogroup" aria-label="Language">
        <input type="radio" name="lang" id="lang-en" value="en">
        <label for="lang-en">EN</label>
        <input type="radio" name="lang" id="lang-pt" value="pt">
        <label for="lang-pt">PT</label>
      </div>
    </div>

    <form id="f" class="search-box">
      <input type="text" id="u" required autofocus autocomplete="off"
             pattern="[A-Za-z0-9_.\-]{1,64}"
             data-i18n-attr="placeholder:inputPlaceholder">
      <button type="submit" id="b" data-i18n="searchBtn"></button>
    </form>

    <div class="toolbar">
      <div class="toolbar-left">
        <span class="toolbar-label" data-i18n="displayLabel"></span>
        <div class="segmented" role="radiogroup" data-i18n-attr="aria-label:displayAria">
          <input type="radio" name="mode" id="m-found" value="found">
          <label for="m-found" data-i18n="modeFound" data-i18n-attr="title:modeFoundTip"></label>
          <input type="radio" name="mode" id="m-live" value="live" checked>
          <label for="m-live" data-i18n="modeLive" data-i18n-attr="title:modeLiveTip"></label>
          <input type="radio" name="mode" id="m-all" value="all">
          <label for="m-all" data-i18n="modeAll" data-i18n-attr="title:modeAllTip"></label>
        </div>
      </div>
      <div class="stats">
        <div class="stat-badge stat-found">
          <span class="dot"></span>
          <span class="num" id="nok">0</span>
          <span class="label" data-i18n="statFound"></span>
        </div>
        <div class="stat-badge stat-miss">
          <span class="dot"></span>
          <span class="num" id="nmiss">0</span>
          <span class="label" data-i18n="statMiss"></span>
        </div>
      </div>
    </div>

    <div class="output-container">
      <div class="output-header">
        <div class="terminal-dots">
          <span class="terminal-dot dot-red"></span>
          <span class="terminal-dot dot-yellow"></span>
          <span class="terminal-dot dot-green"></span>
        </div>
        <span class="terminal-title">Scan Monitor</span>
      </div>
      <div class="output" id="out"></div>
    </div>
  </div>

<script>
const I18N={
  en:{subtitle:"Find social media accounts by username.",inputPlaceholder:"e.g. user123",searchBtn:"Search",searching:"Searching…",displayLabel:"Display",displayAria:"Display mode",modeFound:"Found",modeFoundTip:"Lists only profiles that were found",modeLive:"Live",modeLiveTip:"Shows progress: matches inline, misses as red dashes",modeAll:"Full log",modeAllTip:"Shows the complete log, including every failure",statFound:"found",statMiss:"misses",outEmpty:"Results will appear here.",noHitsYet:"No profiles found yet…",errorPrefix:"Error: "},
  pt:{subtitle:"Procure contas em redes sociais a partir de um nome de usuário.",inputPlaceholder:"ex.: user123",searchBtn:"Buscar",searching:"Buscando…",displayLabel:"Exibição",displayAria:"Modo de exibição",modeFound:"Encontrados",modeFoundTip:"Lista apenas os perfis que foram encontrados",modeLive:"Ao vivo",modeLiveTip:"Mostra progresso: sites encontrados como nomes, falhas como hífens vermelhos",modeAll:"Log completo",modeAllTip:"Mostra o log completo, incluindo todas as falhas",statFound:"encontrados",statMiss:"falhas",outEmpty:"Os resultados aparecerão aqui.",noHitsYet:"Nenhum perfil encontrado ainda…",errorPrefix:"Erro: "}
};

function detectLang(){const s=localStorage.getItem('sherlock_lang');if(s&&I18N[s])return s;return (navigator.language||'en').toLowerCase().startsWith('pt')?'pt':'en';}
let lang=detectLang();
function t(k){return (I18N[lang]&&I18N[lang][k])||I18N.en[k]||k;}

function applyI18n(){
  document.documentElement.lang=lang==='pt'?'pt-br':'en';
  document.querySelectorAll('[data-i18n]').forEach(el=>{el.textContent=t(el.dataset.i18n);});
  document.querySelectorAll('[data-i18n-attr]').forEach(el=>{
    el.dataset.i18nAttr.split(',').forEach(pair=>{
      const [attr,key]=pair.split(':');el.setAttribute(attr.trim(),t(key.trim()));
    });
  });
  document.getElementById('lang-'+lang).checked=true;
  render();
}

document.querySelectorAll('input[name=lang]').forEach(r=>r.addEventListener('change',e=>{
  lang=e.target.value;localStorage.setItem('sherlock_lang',lang);applyI18n();
}));

const f=document.getElementById('f'),u=document.getElementById('u'),b=document.getElementById('b'),o=document.getElementById('out');
const nok=document.getElementById('nok'),nmiss=document.getElementById('nmiss');
let events=[];

function parseLine(line){
  const clean=line.replace(/\x1b\[[0-9;]*m/g,'');
  let m=clean.match(/^\[\+\]\s*([^:]+):\s*(.+)$/);
  if(m) return {type:'hit',site:m[1].trim(),url:m[2].trim(),raw:clean};
  m=clean.match(/^\[-\]\s*([^:]+):\s*(.+)$/);
  if(m) return {type:'miss',site:m[1].trim(),raw:clean};
  if(clean.trim()) return {type:'info',raw:clean};
  return null;
}

function currentMode(){return document.querySelector('input[name=mode]:checked').value;}
function esc(s){return s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}

function render(){
  const mode=currentMode();
  const hits=events.filter(e=>e.type==='hit');
  const misses=events.filter(e=>e.type==='miss');
  const infos=events.filter(e=>e.type==='info');
  if(events.length===0){o.innerHTML=`<span class="placeholder">${esc(t('outEmpty'))}</span>`;nok.textContent='0';nmiss.textContent='0';return;}
  let html='';
  if(mode==='found'){
    html=hits.length===0
      ? `<span class="placeholder">${esc(t('noHitsYet'))}</span>`
      : hits.map(h=>`<div class="hit">[+] ${esc(h.site)}: <a href="${esc(h.url)}" target="_blank" rel="noopener">${esc(h.url)}</a></div>`).join('');
  } else if(mode==='live'){
    const banner=infos.slice(0,4).map(i=>`<div class="info">${esc(i.raw)}</div>`).join('');
    const rows=[];let dashes=[];
    const flush=()=>{if(dashes.length){rows.push(`<div class="visual">${dashes.join(' ')}</div>`);dashes=[];}};
    for(const e of events){
      if(e.type==='hit'){flush();rows.push(`<div class="hit">[+] <a href="${esc(e.url)}" target="_blank" rel="noopener">${esc(e.site)}</a>: ${esc(e.url)}</div>`);}
      else if(e.type==='miss') dashes.push('<span class="dash-miss">-</span>');
    }
    flush();
    html=banner+rows.join('');
  } else {
    html=events.map(e=>{
      if(e.type==='hit') return `<div class="hit">[+] ${esc(e.site)}: <a href="${esc(e.url)}" target="_blank" rel="noopener">${esc(e.url)}</a></div>`;
      if(e.type==='miss') return `<div class="miss">${esc(e.raw)}</div>`;
      return `<div class="info">${esc(e.raw)}</div>`;
    }).join('');
  }
  o.innerHTML=html;
  o.scrollTop=o.scrollHeight;
  nok.textContent=hits.length;
  nmiss.textContent=misses.length;
}

document.querySelectorAll('input[name=mode]').forEach(r=>r.addEventListener('change',render));

f.onsubmit=async e=>{
  e.preventDefault();
  b.disabled=true;b.textContent=t('searching');
  events=[];render();
  try{
    const r=await fetch('/search?u='+encodeURIComponent(u.value.trim()));
    const reader=r.body.getReader();const dec=new TextDecoder();let buf='';
    while(true){
      const {done,value}=await reader.read();if(done)break;
      buf+=dec.decode(value,{stream:true});
      const lines=buf.split('\n');buf=lines.pop();
      for(const ln of lines){const p=parseLine(ln);if(p)events.push(p);}
      render();
    }
    if(buf){const p=parseLine(buf);if(p){events.push(p);render();}}
  }catch(err){events.push({type:'info',raw:t('errorPrefix')+err.message});render();}
  b.disabled=false;b.textContent=t('searchBtn');
};

applyI18n();
</script>
</body>
</html>"""


def create_app() -> "Flask":
    """Build and return the Flask application."""
    app = Flask(__name__)

    @app.route("/")
    def index() -> str:
        return render_template_string(PAGE_TEMPLATE)

    @app.route("/search")
    def search() -> Response:
        username = request.args.get("u", "").strip()
        if not USERNAME_PATTERN.fullmatch(username):
            return Response("Invalid username.", status=400, mimetype="text/plain")
        return Response(_stream_scan(username), mimetype="text/plain")

    return app


def _stream_scan(username: str) -> Iterator[str]:
    """Run a Sherlock scan as a subprocess and yield its output line by line."""
    proc = subprocess.Popen(
        [
            sys.executable,
            "-u",
            "-m",
            "sherlock_project",
            "--print-all",
            "--no-color",
            "--timeout",
            str(SCAN_TIMEOUT_SECONDS),
            username,
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        bufsize=1,
        text=True,
        cwd=os.getcwd(),
    )
    try:
        assert proc.stdout is not None
        for line in proc.stdout:
            yield line
    finally:
        proc.wait()


def main() -> None:
    """Entry point for `python -m sherlock_project.web`."""
    host = os.environ.get("SHERLOCK_WEB_HOST", DEFAULT_HOST)
    port = int(os.environ.get("SHERLOCK_WEB_PORT", DEFAULT_PORT))
    print(f"Sherlock web UI running at http://{host}:{port}")
    create_app().run(host=host, port=port, debug=False)


if __name__ == "__main__":
    main()
