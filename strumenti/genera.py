#!/usr/bin/env python3
"""Genera le pagine quiz HTML da modello/uc/*.yaml e unita/<UC>/*.yaml.

Per ogni UC con almeno un quiz (tipologia Q) produce quiz/<UC>.html, una pagina autonoma
leggibile da telefono, computer e totem. Le domande sono in ordine casuale, le risposte mescolate;
dopo ogni risposta compare la spiegazione con il descrittore regionale verificato.

Uso: python3 strumenti/genera.py   (dalla cartella principale del repository)
"""
import glob
import html
import json
import os

import yaml

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGINA = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Quiz · __TITOLO__ · FACA</title>
<style>
  :root { --ink:#14213d; --muted:#5c677d; --line:#d9dee7; --ok:#15803d; --ko:#b91c1c; --bg:#f7f8fb; --accent:#1d4ed8; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; color:var(--ink); background:var(--bg); line-height:1.5; }
  header { background:var(--ink); color:#fff; padding:1.25rem; }
  header a { color:#cbd5e1; font-size:.85rem; text-decoration:none; }
  header h1 { margin:.4rem 0 .2rem; font-size:1.25rem; }
  header p { margin:0; color:#cbd5e1; font-size:.9rem; }
  main { max-width:44rem; margin:0 auto; padding:1.25rem; }
  .barra { height:6px; background:var(--line); border-radius:3px; overflow:hidden; margin-bottom:1rem; }
  .barra div { height:100%; background:var(--accent); width:0; transition:width .3s; }
  .card { background:#fff; border:1px solid var(--line); border-radius:12px; padding:1.25rem; }
  .meta { color:var(--muted); font-size:.8rem; margin-bottom:.5rem; }
  .domanda { font-size:1.08rem; font-weight:600; margin:0 0 1rem; }
  button.opz { display:block; width:100%; text-align:left; font:inherit; padding:.85rem 1rem; margin:.5rem 0;
    border:1px solid var(--line); border-radius:10px; background:#fff; cursor:pointer; }
  button.opz:hover:not([disabled]) { border-color:var(--accent); }
  button.opz.ok { border-color:var(--ok); background:#f0fdf4; }
  button.opz.ko { border-color:var(--ko); background:#fef2f2; }
  .spiega { margin-top:1rem; padding:1rem; border-radius:10px; background:#f1f5f9; font-size:.95rem; }
  .spiega b { display:block; margin-bottom:.25rem; }
  .descr { margin-top:.75rem; font-size:.8rem; color:var(--muted); }
  .avanti { margin-top:1rem; font:inherit; padding:.7rem 1.4rem; border:0; border-radius:10px; background:var(--accent); color:#fff; cursor:pointer; }
  .esito h2 { margin-top:0; }
  .nota { color:var(--muted); font-size:.85rem; margin-top:1.5rem; }
</style>
</head>
<body>
<header>
  <a href="../index.html">← FACA · Test per la valutazione delle competenze</a>
  <h1>__TITOLO__</h1>
  <p>Unità di competenza __CODICE__ · EQF __EQF__ · __QUAL__</p>
</header>
<main>
  <div class="barra"><div id="avanz"></div></div>
  <div class="card" id="scheda"></div>
  <p class="nota">Quiz di autovalutazione. Ogni domanda verifica una conoscenza del Repertorio regionale delle qualificazioni della Campania. L'esito non costituisce validazione delle competenze, che spetta all'Organismo valutativo del SIV.</p>
</main>
<script>
const DOMANDE = __DATI__;
function mescola(a){ for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];} return a; }
const ordine = mescola(DOMANDE.map((_,i)=>i));
let pos = 0, giuste = 0;
const scheda = document.getElementById('scheda'), barra = document.getElementById('avanz');
function esc(s){ const d=document.createElement('div'); d.textContent=s; return d.innerHTML; }
function mostra(){
  barra.style.width = (pos/DOMANDE.length*100)+'%';
  if (pos >= DOMANDE.length) { return fine(); }
  const q = DOMANDE[ordine[pos]];
  const opz = mescola([{t:q.ok,v:true}, ...q.no.map(t=>({t,v:false}))]);
  scheda.innerHTML = `<div class="meta">Domanda ${pos+1} di ${DOMANDE.length} · ${esc(q.codice)}</div>
    <p class="domanda">${esc(q.testo)}</p>` +
    opz.map((o,i)=>`<button class="opz" data-v="${o.v}">${esc(o.t)}</button>`).join('');
  scheda.querySelectorAll('button.opz').forEach(b=>b.onclick=()=>rispondi(b,q));
}
function rispondi(b,q){
  const giusta = b.dataset.v === 'true';
  if (giusta) giuste++;
  scheda.querySelectorAll('button.opz').forEach(x=>{ x.disabled=true; if(x.dataset.v==='true') x.classList.add('ok'); });
  if (!giusta) b.classList.add('ko');
  scheda.insertAdjacentHTML('beforeend', `<div class="spiega"><b>${giusta?'Risposta corretta.':'Risposta non corretta.'}</b>${esc(q.spiega)}
    <div class="descr">Conoscenza verificata (${esc(q.descr_id)}): «${esc(q.descr)}»</div></div>
    <button class="avanti">${pos+1<DOMANDE.length?'Domanda successiva':'Vedi il risultato'}</button>`);
  scheda.querySelector('.avanti').onclick=()=>{ pos++; mostra(); window.scrollTo(0,0); };
}
function fine(){
  const perc = Math.round(giuste/DOMANDE.length*100);
  scheda.innerHTML = `<div class="esito"><h2>${giuste} risposte corrette su ${DOMANDE.length} (${perc}%)</h2>
    <p>${perc>=80?'Buona padronanza delle conoscenze di questa unità di competenza.':perc>=60?'Conoscenze in parte presenti: rivedi le spiegazioni delle domande sbagliate.':'Le conoscenze di questa unità vanno consolidate prima di una valutazione.'}</p>
    <button class="avanti" onclick="location.reload()">Ricomincia</button></div>`;
}
mostra();
</script>
</body>
</html>
"""


def main():
    uc = {}
    for f in glob.glob(os.path.join(RADICE, "modello", "uc", "*.yaml")):
        d = yaml.safe_load(open(f, encoding="utf-8"))
        uc[str(d["codice"])] = d
    os.makedirs(os.path.join(RADICE, "quiz"), exist_ok=True)
    generate = []
    for cartella in sorted(glob.glob(os.path.join(RADICE, "unita", "*"))):
        if not os.path.isdir(cartella):
            continue
        codice_uc = os.path.basename(cartella)
        domande = []
        for f in sorted(glob.glob(os.path.join(cartella, "*.yaml"))):
            u = yaml.safe_load(open(f, encoding="utf-8"))
            if u["uso_siv"]["tipologia"] != "Q" or u["stato"] == "ritirata":
                continue
            e, a = u["esito"], u["ancoraggio"]
            domande.append({
                "codice": u["codice"], "testo": u["stimolo"]["consegna"].strip(),
                "ok": e["risposta_corretta"], "no": e["distrattori"], "spiega": e["spiegazione"].strip(),
                "descr_id": u["codice"].split("-")[2], "descr": a["descrittore_testo"],
            })
        if not domande or codice_uc not in uc:
            continue
        d = uc[codice_uc]
        pagina = (PAGINA.replace("__TITOLO__", html.escape(d["titolo"]))
                  .replace("__CODICE__", html.escape(str(d.get("codice_regionale") or d["codice"])))
                  .replace("__EQF__", str(d["eqf"]))
                  .replace("__QUAL__", html.escape(", ".join(d["qualificazioni"])))
                  .replace("__DATI__", json.dumps(domande, ensure_ascii=False)))
        out = os.path.join(RADICE, "quiz", f"{codice_uc}.html")
        open(out, "w", encoding="utf-8").write(pagina)
        generate.append((codice_uc, len(domande)))
    for c, n in generate:
        print(f"quiz/{c}.html · {n} domande")


if __name__ == "__main__":
    main()
