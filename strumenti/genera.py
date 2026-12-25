#!/usr/bin/env python3
"""Genera l'intero sito FACA a partire dai dati del repository.

Legge modello/uc/*.yaml (unità di competenza), modello/sessioni.yaml (struttura delle sessioni di verifica,
documenti, prove pratiche) e unita/<UC>/*.yaml (unità di test) e produce:

  index.html               pagina di ingresso: scelta della sessione di verifica
  sessione/<UC>.html       sessione di verifica di un'unità di competenza
  quiz/<UC>.html           test scritti sulle conoscenze
  prove/<codice>.html      scheda descrittiva di ogni prova pratica
  esito/<UC>.html          scheda di registrazione dell'esito (segnaposto)
  documenti.html           schede regionali delle qualificazioni da consultare e scaricare

Uso: python3 strumenti/genera.py   (dalla cartella principale del repository)
"""
import glob
import html
import json
import os

import yaml

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

AVVERTENZA = ("Versione di prova. Le unità di test e le prove pratiche sono in bozza: prima di qualsiasi uso "
              "a fini di validazione o certificazione devono essere riviste e validate dall'Esperto SEP "
              "economico-professionale e dal TAV (Tecnico della pianificazione e realizzazione di attività valutative).")

CSS = """
:root { --ink:#14213d; --muted:#5c677d; --line:#d9dee7; --accent:#1d4ed8; --bg:#f7f8fb; --ok:#15803d; --ko:#b91c1c; }
* { box-sizing:border-box; }
body { margin:0; font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; color:var(--ink); background:var(--bg); line-height:1.5; }
a { color:var(--accent); }
header { background:var(--ink); color:#fff; padding:1.5rem 1.25rem; }
header .briciole a { color:#cbd5e1; font-size:.85rem; text-decoration:none; }
header h1 { margin:.35rem 0 .25rem; font-size:1.4rem; }
header p { margin:0; color:#cbd5e1; max-width:48rem; font-size:.95rem; }
main { max-width:56rem; margin:0 auto; padding:1.25rem 1.25rem 3rem; }
.avviso { background:#fff7ed; border:1px solid #fdba74; color:#7c2d12; border-radius:10px; padding:.8rem 1rem; font-size:.9rem; margin:0 0 1.25rem; }
.avviso b { display:block; margin-bottom:.15rem; }
h2 { font-size:1.12rem; margin:2rem 0 .6rem; }
h2 .n { display:inline-block; width:1.7rem; height:1.7rem; line-height:1.7rem; text-align:center; border-radius:50%; background:var(--ink); color:#fff; font-size:.85rem; margin-right:.5rem; }
h3 { font-size:1rem; margin:1.25rem 0 .5rem; }
.grid { display:grid; gap:1rem; grid-template-columns:repeat(auto-fit,minmax(16rem,1fr)); }
.card { background:#fff; border:1px solid var(--line); border-radius:12px; padding:1rem 1.1rem; }
.card h3 { margin:0 0 .35rem; }
.card p { margin:.2rem 0; color:var(--muted); font-size:.92rem; }
a.card { display:block; text-decoration:none; color:inherit; }
a.card:hover { border-color:var(--accent); }
.tag { display:inline-block; font-size:.72rem; padding:.1rem .55rem; border-radius:999px; background:#e2e8f0; color:#334155; margin-right:.3rem; }
.tag.sim { background:#ede9fe; color:#5b21b6; }
.tag.trad { background:#dcfce7; color:#166534; }
.tag.bozza { background:#dbeafe; color:#1e40af; }
.tag.dasv { background:#fef3c7; color:#92400e; }
ul.lista { padding-left:1.1rem; } ul.lista li { margin:.3rem 0; }
.meta { color:var(--muted); font-size:.85rem; }
table { width:100%; border-collapse:collapse; background:#fff; font-size:.9rem; }
th, td { text-align:left; padding:.55rem .6rem; border-bottom:1px solid var(--line); vertical-align:top; }
th { background:#f1f5f9; }
footer { color:var(--muted); font-size:.8rem; text-align:center; padding:1.5rem; }
"""


def pagina(titolo, briciole, h1, sottotitolo, corpo, prefisso=""):
    bric = " · ".join(f'<a href="{prefisso}{u}">{E(t)}</a>' for t, u in briciole)
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titolo)} · FACA</title>
<link rel="stylesheet" href="{prefisso}assets/stile.css">
<link rel="manifest" href="{prefisso}manifest.webmanifest">
<meta name="theme-color" content="#14213d">
<link rel="icon" type="image/png" href="{prefisso}assets/icone/favicon-32.png">
<link rel="apple-touch-icon" href="{prefisso}assets/icone/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="FACA">
<script>if("serviceWorker" in navigator){{navigator.serviceWorker.register("{prefisso}sw.js").catch(function(){{}});}}</script>
</head>
<body>
<header>
  <div class="briciole">{bric}</div>
  <h1>{E(h1)}</h1>
  <p>{sottotitolo}</p>
</header>
<main>
<div class="avviso"><b>Avvertenza</b>{E(AVVERTENZA)}</div>
{corpo}
</main>
<footer>FACA · Fondazione Aerospazio Campania Academy · Sistema di test per la sperimentazione della procedura SIV della Regione Campania</footer>
</body>
</html>
"""


def carica():
    uc = {}
    for f in glob.glob(os.path.join(RADICE, "modello", "uc", "*.yaml")):
        d = yaml.safe_load(open(f, encoding="utf-8"))
        uc[str(d["codice"])] = d
    sess = yaml.safe_load(open(os.path.join(RADICE, "modello", "sessioni.yaml"), encoding="utf-8"))["sessioni"]
    quiz = {}
    for cartella in glob.glob(os.path.join(RADICE, "unita", "*")):
        domande = []
        for f in sorted(glob.glob(os.path.join(cartella, "*.yaml"))):
            u = yaml.safe_load(open(f, encoding="utf-8"))
            if u["uso_siv"]["tipologia"] != "Q" or u["stato"] == "ritirata":
                continue
            e, a = u["esito"], u["ancoraggio"]
            domande.append({"codice": u["codice"], "testo": u["stimolo"]["consegna"].strip(),
                            "ok": e["risposta_corretta"], "no": e["distrattori"], "spiega": e["spiegazione"].strip(),
                            "descr_id": u["codice"].split("-")[2], "descr": a["descrittore_testo"]})
        quiz[os.path.basename(cartella)] = domande
    return uc, sess, quiz


def intestazione_uc(d):
    cod = d.get("codice_regionale") or f"{d['codice']} (codice regionale da acquisire)"
    ada = ", ".join(d["ada"]) if isinstance(d["ada"], list) else d["ada"]
    return f"Unità di competenza {E(str(cod))} · EQF {d['eqf']} · SEP {E(d['sep'])} · {E(ada)}"


QUIZ_SCRIPT = """
<div class="card" id="scheda"></div>
<script>
const DOMANDE = __DATI__;
function mescola(a){ for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];} return a; }
const ordine = mescola(DOMANDE.map((_,i)=>i));
let pos = 0, giuste = 0;
const scheda = document.getElementById('scheda');
function esc(s){ const d=document.createElement('div'); d.textContent=s; return d.innerHTML; }
function mostra(){
  if (pos >= DOMANDE.length) { return fine(); }
  const q = DOMANDE[ordine[pos]];
  const opz = mescola([{t:q.ok,v:true}, ...q.no.map(t=>({t,v:false}))]);
  scheda.innerHTML = `<div class="meta">Domanda ${pos+1} di ${DOMANDE.length} · ${esc(q.codice)}</div>
    <p style="font-size:1.08rem;font-weight:600">${esc(q.testo)}</p>` +
    opz.map(o=>`<button class="opz" data-v="${o.v}">${esc(o.t)}</button>`).join('');
  scheda.querySelectorAll('button.opz').forEach(b=>b.onclick=()=>rispondi(b,q));
}
function rispondi(b,q){
  const giusta = b.dataset.v === 'true';
  if (giusta) giuste++;
  scheda.querySelectorAll('button.opz').forEach(x=>{ x.disabled=true; if(x.dataset.v==='true') x.classList.add('ok'); });
  if (!giusta) b.classList.add('ko');
  scheda.insertAdjacentHTML('beforeend', `<div class="spiega"><b>${giusta?'Risposta corretta.':'Risposta non corretta.'}</b>${esc(q.spiega)}
    <div class="meta" style="margin-top:.6rem">Conoscenza verificata (${esc(q.descr_id)}): «${esc(q.descr)}»</div></div>
    <button class="avanti">${pos+1<DOMANDE.length?'Domanda successiva':'Vedi il risultato'}</button>`);
  scheda.querySelector('.avanti').onclick=()=>{ pos++; mostra(); window.scrollTo(0,0); };
}
function fine(){
  const perc = Math.round(giuste/DOMANDE.length*100);
  scheda.innerHTML = `<h2 style="margin-top:0">${giuste} risposte corrette su ${DOMANDE.length} (${perc}%)</h2>
    <p>${perc>=80?'Buona padronanza delle conoscenze di questa unità di competenza.':perc>=60?'Conoscenze in parte presenti: rivedi le spiegazioni delle domande sbagliate.':'Le conoscenze di questa unità vanno consolidate prima di una valutazione.'}</p>
    <button class="avanti" onclick="location.reload()">Ricomincia</button>
    <p><a href="../sessione/__UC__.html">Torna alla sessione di verifica</a></p>`;
}
mostra();
</script>
<style>
button.opz { display:block; width:100%; text-align:left; font:inherit; padding:.85rem 1rem; margin:.5rem 0; border:1px solid var(--line); border-radius:10px; background:#fff; cursor:pointer; color:var(--ink); }
button.opz:hover:not([disabled]) { border-color:var(--accent); }
button.opz.ok { border-color:var(--ok); background:#f0fdf4; }
button.opz.ko { border-color:var(--ko); background:#fef2f2; }
.spiega { margin-top:1rem; padding:1rem; border-radius:10px; background:#f1f5f9; font-size:.95rem; }
.spiega b { display:block; margin-bottom:.25rem; }
.avanti { margin-top:1rem; font:inherit; padding:.7rem 1.4rem; border:0; border-radius:10px; background:var(--accent); color:#fff; cursor:pointer; }
</style>
<p class="meta">Test scritto di autovalutazione sulle conoscenze del Repertorio regionale. L'esito non costituisce validazione delle competenze, che spetta all'Organismo valutativo nella procedura sperimentale SIV.</p>
"""


def genera_quiz(c, d, domande, s):
    corpo = QUIZ_SCRIPT.replace("__DATI__", json.dumps(domande, ensure_ascii=False)).replace("__UC__", c)
    return pagina(f"Test scritto · {d['titolo']}",
                  [("FACA", "index.html"), (s["qualificazione"], f"sessione/{c}.html")],
                  d["titolo"], intestazione_uc(d) + " · Verifica delle conoscenze", corpo, "../")


def genera_prova(p, d, s):
    abil = {a["id"]: a["testo"] for a in d["abilita"]}
    tipo = "Con simulatore" if p["tipo"] == "simulatore" else "Con strumenti e attrezzature tradizionali"
    righe = "".join(f"<li><b>{E(a)}</b> · {E(abil[a])}</li>" for a in p["abilita"])
    sic = f"<h3>Sicurezza</h3><p>{E(p['sicurezza'])}</p>" if p.get("sicurezza") else ""
    corpo = f"""
<p><span class="tag {'sim' if p['tipo']=='simulatore' else 'trad'}">{tipo}</span><span class="tag bozza">bozza</span><span class="meta">{E(p['codice'])} · durata indicativa {p['tempo_min']} minuti</span></p>
<h3>Che cosa fa il candidato</h3><p>{E(p['descrizione'])}</p>
<h3>Strumenti e attrezzature</h3><p>{E(p['strumenti'])}</p>
<h3>Abilità del Repertorio verificate</h3><ul class="lista">{righe}</ul>
{sic}
<h3>Valutazione</h3>
<p>Indicatori osservabili, livelli (minimo, medio, massimo) e soglia di superamento sono da definire con l'Esperto SEP e il TAV,
nel rispetto della procedura sperimentale SIV: prova in presenza, in un contesto assimilabile a quello reale, con descrizione tecnica come alternativa quando la prova non è praticabile.</p>
<p><a href="../sessione/{E(s['uc'])}.html">Torna alla sessione di verifica</a></p>
"""
    return pagina(p["titolo"], [("FACA", "index.html"), (s["qualificazione"], f"sessione/{s['uc']}.html")],
                  p["titolo"], intestazione_uc(d) + " · Prova pratica", corpo, "../")


ESITO_SCRIPT = """
<div class="avviso" style="background:#eef2ff;border-color:#a5b4fc;color:#1e1b4b"><b>Segnaposto</b>Questa scheda è un prototipo di registrazione dell'esito. I dati restano solo su questo dispositivo e nel file che si scarica: non vengono inviati alla Regione né archiviati da FACA. La registrazione ufficiale sarà integrata dopo la validazione della procedura.</div>
<div class="card">
<h3>Dati della sessione</h3>
<div class="campi">
<label>Candidato (nome o codice)<input id="candidato"></label>
<label>Data della verifica<input id="data" type="date"></label>
<label>Esperto SEP<input id="esperto"></label>
<label>TAV<input id="tav"></label>
</div>
</div>

<div class="card">
<h3>Verifica delle conoscenze</h3>
<label class="riga"><input type="checkbox" id="quiz_svolto"> Test scritto svolto</label>
<div class="campi">
<label>Risposte corrette<input id="quiz_ok" type="number" min="0" max="__NQ__"> <span class="meta">su __NQ__</span></label>
<label>Giudizio di copertura<select id="quiz_giudizio"><option value="">—</option><option>minimo</option><option>medio</option><option>massimo</option></select></label>
</div>
</div>

<div class="card">
<h3>Prove pratiche</h3>
<table id="prove"><tr><th>Prova</th><th>Stato</th><th>Esito</th><th>Note</th></tr>__RIGHE__</table>
</div>

<div class="card">
<h3>Esito dell'unità di competenza</h3>
<label>Esito<select id="esito_uc"><option value="">— da esprimere a verifica completa —</option><option>idonea</option><option>non idonea</option></select></label>
<label style="display:block;margin-top:.6rem">Osservazioni<textarea id="osservazioni" rows="3"></textarea></label>
</div>

<div class="pulsanti">
<button class="btn" id="b_intermedia">Pubblica la scheda intermedia</button>
<button class="btn primario" id="b_chiudi">Chiudi la scheda per la validazione finale</button>
</div>
<p class="meta" id="msg"></p>

<div id="riepilogo"></div>

<script>
const UC = __UC_JSON__;
const PROVE = __PROVE_JSON__;
const CHIAVE = 'faca-esito-' + UC.codice;
const $ = id => document.getElementById(id);
const campi = ['candidato','data','esperto','tav','quiz_ok','quiz_giudizio','esito_uc','osservazioni'];
function leggi(){
  const d = {}; campi.forEach(c => d[c] = $(c).value); d.quiz_svolto = $('quiz_svolto').checked;
  d.prove = PROVE.map(p => ({codice:p.codice, titolo:p.titolo, tipo:p.tipo,
    stato: $('st_'+p.codice).value, esito: $('es_'+p.codice).value, note: $('no_'+p.codice).value}));
  return d;
}
function scrivi(d){
  campi.forEach(c => { if (d[c] !== undefined) $(c).value = d[c]; });
  $('quiz_svolto').checked = !!d.quiz_svolto;
  (d.prove||[]).forEach(p => { if ($('st_'+p.codice)) { $('st_'+p.codice).value=p.stato; $('es_'+p.codice).value=p.esito; $('no_'+p.codice).value=p.note; } });
}
try { const s = localStorage.getItem(CHIAVE); if (s) scrivi(JSON.parse(s)); } catch(e) {}
document.addEventListener('input', () => { try { localStorage.setItem(CHIAVE, JSON.stringify(leggi())); } catch(e) {} });
function esc(s){ const x=document.createElement('div'); x.textContent=s==null?'':s; return x.innerHTML; }
function problemi(d){
  const p = [];
  if (!d.candidato) p.push('manca il candidato');
  if (!d.esperto || !d.tav) p.push("mancano l'Esperto SEP o il TAV");
  if (!d.quiz_svolto || !d.quiz_giudizio) p.push('verifica delle conoscenze non registrata');
  d.prove.forEach(x => { if (x.stato === 'svolta' && !x.esito) p.push('esito mancante per ' + x.codice); });
  return p;
}
function riepilogo(d, finale){
  const svolte = d.prove.filter(x => x.stato === 'svolta');
  const dafare = d.prove.filter(x => x.stato === 'da svolgere');
  const na = d.prove.filter(x => x.stato === 'non prevista');
  const lista = a => a.length ? '<ul class="lista">' + a.map(x => `<li><b>${esc(x.codice)}</b> · ${esc(x.titolo)}${x.esito?' · esito '+esc(x.esito):''}${x.note?' · '+esc(x.note):''}</li>`).join('') + '</ul>' : '<p class="meta">Nessuna.</p>';
  return `<div class="card scheda-esito">
  <p><span class="tag ${finale?'trad':'dasv'}">${finale?'SCHEDA COMPLETA · pronta per la validazione finale':'SCHEDA INTERMEDIA · verifica non ancora completa'}</span></p>
  <h3>Scheda di esito · ${esc(UC.titolo)}</h3>
  <p class="meta">${esc(UC.intestazione)}<br>Qualificazione: ${esc(UC.qualificazione)}</p>
  <table>
   <tr><th>Candidato</th><td>${esc(d.candidato)}</td></tr>
   <tr><th>Data</th><td>${esc(d.data)}</td></tr>
   <tr><th>Organismo valutativo</th><td>Esperto SEP: ${esc(d.esperto)} · TAV: ${esc(d.tav)}</td></tr>
   <tr><th>Conoscenze</th><td>${d.quiz_svolto?'Test scritto svolto: '+esc(d.quiz_ok)+' risposte corrette su '+UC.nq+' · copertura '+esc(d.quiz_giudizio||'—'):'Test scritto non ancora svolto'}</td></tr>
   <tr><th>Esito dell'unità</th><td>${finale?esc(d.esito_uc):'da esprimere a verifica completa'}</td></tr>
  </table>
  <h3>Prove pratiche svolte</h3>${lista(svolte)}
  <h3>Prove pratiche da svolgere</h3>${lista(dafare)}
  ${na.length?'<h3>Prove non previste per questo candidato</h3>'+lista(na):''}
  ${d.osservazioni?'<h3>Osservazioni</h3><p>'+esc(d.osservazioni)+'</p>':''}
  <p class="meta">Generata il ${new Date().toLocaleString('it-IT')} · prototipo FACA, senza valore di attestazione.</p>
  <div class="pulsanti"><button class="btn" onclick="window.print()">Stampa o salva in PDF</button><button class="btn" id="b_scarica">Scarica i dati (JSON)</button></div>
  </div>`;
}
function mostra(finale){
  const d = leggi();
  const p = problemi(d);
  if (finale) {
    if (d.prove.some(x => x.stato === 'da svolgere')) p.push('ci sono prove pratiche ancora da svolgere: pubblica la scheda intermedia');
    if (!d.esito_uc) p.push("manca l'esito dell'unità di competenza");
  }
  if (p.length && (finale || !d.candidato)) { $('msg').textContent = 'Non posso ' + (finale?'chiudere':'pubblicare') + ' la scheda: ' + p.join('; ') + '.'; return; }
  $('msg').textContent = p.length ? 'Scheda intermedia pubblicata. Da completare: ' + p.join('; ') + '.' : '';
  $('riepilogo').innerHTML = riepilogo(d, finale);
  $('b_scarica').onclick = () => {
    const blob = new Blob([JSON.stringify({uc:UC, finale, ...d}, null, 2)], {type:'application/json'});
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
    a.download = 'esito_' + UC.codice + '_' + (d.candidato||'candidato').replace(/[^A-Za-z0-9]+/g,'_') + (finale?'_finale':'_intermedia') + '.json'; a.click();
  };
  $('riepilogo').scrollIntoView({behavior:'smooth'});
}
$('b_intermedia').onclick = () => mostra(false);
$('b_chiudi').onclick = () => mostra(true);
</script>
<style>
.card { margin-bottom:1rem; }
.campi { display:grid; gap:.75rem; grid-template-columns:repeat(auto-fit,minmax(13rem,1fr)); }
label { font-size:.88rem; color:var(--muted); }
input, select, textarea { display:block; width:100%; font:inherit; color:var(--ink); padding:.45rem .55rem; border:1px solid var(--line); border-radius:8px; margin-top:.2rem; background:#fff; }
label.riga { display:flex; gap:.5rem; align-items:center; margin-bottom:.6rem; color:var(--ink); }
label.riga input { width:auto; margin:0; }
#prove select, #prove input { min-width:7rem; }
.pulsanti { display:flex; flex-wrap:wrap; gap:.6rem; margin:1rem 0; }
.btn { font:inherit; padding:.7rem 1.2rem; border-radius:10px; border:1px solid var(--accent); background:#fff; color:var(--accent); cursor:pointer; }
.btn.primario { background:var(--accent); color:#fff; }
.scheda-esito { border:2px solid var(--ink); }
@media print { header, .avviso, .card:not(.scheda-esito), .pulsanti, #msg, footer { display:none !important; } .scheda-esito { border:0; } }
</style>
"""


def genera_esito(s, d, nq):
    righe = ""
    for p in s["prove"]:
        c = E(p["codice"])
        tipo = "simulatore" if p["tipo"] == "simulatore" else "tradizionale"
        righe += (f'<tr><td><a href="../prove/{c}.html">{E(p["titolo"])}</a><br><span class="meta">{c} · {tipo}</span></td>'
                  f'<td><select id="st_{c}"><option>da svolgere</option><option>svolta</option><option>non prevista</option></select></td>'
                  f'<td><select id="es_{c}"><option value="">—</option><option>minimo</option><option>medio</option><option>massimo</option><option>non superata</option></select></td>'
                  f'<td><input id="no_{c}"></td></tr>')
    ucj = {"codice": s["uc"], "titolo": d["titolo"], "qualificazione": s["qualificazione"],
           "intestazione": html.unescape(intestazione_uc(d)), "nq": nq}
    prj = [{"codice": p["codice"], "titolo": p["titolo"], "tipo": p["tipo"]} for p in s["prove"]]
    corpo = (ESITO_SCRIPT.replace("__RIGHE__", righe).replace("__NQ__", str(nq))
             .replace("__UC_JSON__", json.dumps(ucj, ensure_ascii=False))
             .replace("__PROVE_JSON__", json.dumps(prj, ensure_ascii=False)))
    return pagina(f"Esito · {d['titolo']}",
                  [("FACA", "index.html"), (s["qualificazione"], f"sessione/{s['uc']}.html")],
                  d["titolo"], intestazione_uc(d) + " · Registrazione dell'esito", corpo, "../")


def genera_sessione(s, d, domande, uc_tutte, sess_per_uc):
    c = s["uc"]
    nota = f'<p class="meta">{E(s["nota_qualificazione"])}</p>' if s.get("nota_qualificazione") else ""
    docs = "".join(f'<li><a href="{E(x["url"])}" target="_blank" rel="noopener">{E(x["titolo"])}</a></li>' for x in s["documenti"])
    quiz = (f'<a class="card attiva" href="../quiz/{E(c)}.html"><span class="badge-attiva">Funzione attiva</span><h3>Test scritto sulle conoscenze ›</h3>'
            f'<p>{len(domande)} domande, una o più per ciascuna conoscenza dell\'unità · in bozza</p></a>'
            if domande else '<p class="meta">Test scritto in preparazione.</p>')

    def gruppo(tipo, etichetta):
        pr = [p for p in s["prove"] if p["tipo"] == tipo]
        if not pr:
            return f"<h3>{etichetta}</h3><p class='meta'>Nessuna prova prevista per ora.</p>"
        cards = "".join(f'<a class="card" href="../prove/{E(p["codice"])}.html"><h3>{E(p["titolo"])}</h3>'
                        f'<p>Abilità {", ".join(p["abilita"])} · {p["tempo_min"]} min</p></a>' for p in pr)
        return f"<h3>{etichetta}</h3><div class='grid'>{cards}</div>"

    coperte = {a for p in s["prove"] for a in p["abilita"]}
    scoperte = [a["id"] for a in d["abilita"] if a["id"] not in coperte]
    nota_cop = (f"<p class='meta'>Abilità non ancora coperte da una prova: {', '.join(scoperte)}.</p>" if scoperte
                else "<p class='meta'>Tutte le abilità dell'unità sono coperte da almeno una prova.</p>")

    altre = ""
    for a in s.get("altre_uc", []):
        if a["codice"] in sess_per_uc:
            altre += f'<li><a href="{E(a["codice"])}.html">{E(a["titolo"])}</a> <span class="tag bozza">{E(a["stato"])}</span></li>'
        else:
            altre += f'<li>{E(a["titolo"])} ({E(a["codice"])}) <span class="tag dasv">{E(a["stato"])}</span></li>'
    if not altre:
        altre = "<li class='meta'>Elenco da acquisire dalla scheda regionale della qualificazione.</li>"
    trasv = "".join(f'<li><a href="{E(t)}.html">{E(uc_tutte[t]["titolo"])}</a> <span class="tag bozza">test scritto in bozza</span></li>'
                    for t in s.get("trasversali", []))
    trasv = f"<h3>Competenze trasversali</h3><ul class='lista'>{trasv}</ul>" if trasv else ""

    corpo = f"""
<p class="meta">Qualificazione: <b>{E(s['qualificazione'])}</b> · Processo {E(s['processo'])}</p>
{nota}
<h2><span class="n">1</span>La qualificazione e i documenti di riferimento</h2>
<p>Prima della verifica, candidato e Organismo valutativo consultano la scheda regionale che descrive la qualificazione e l'unità di competenza.</p>
<ul class="lista">{docs}</ul>
<p><a href="../documenti.html">Tutti i documenti delle qualificazioni</a></p>

<h2><span class="n">2</span>Verifica delle conoscenze</h2>
{quiz}

<h2><span class="n">3</span>Prove pratiche sulle abilità</h2>
{gruppo('tradizionale', 'Con strumenti e attrezzature tradizionali')}
{gruppo('simulatore', 'Con simulatore')}
{nota_cop}

<h2><span class="n">4</span>Esito della verifica</h2>
<p>Secondo la procedura sperimentale SIV, l'Organismo valutativo esprime per ciascuna abilità e conoscenza un giudizio di presidio (minimo, medio, massimo) nell'esame tecnico delle evidenze; la valutazione diretta in laboratorio riguarda le abilità e conoscenze presidiate a livello minimo o medio. La valutazione finale dell'unità di competenza è idonea o non idonea ed è riportata dal TAV nell'Allegato 5 (Procedura SIV, par. 3.3.1.3). </p>
<p><a class="card" href="../esito/{E(c)}.html" style="border-color:var(--accent)"><b>Registra l'esito della verifica</b><br><span class='meta'>Il verificatore segna test scritti e prove pratiche svolte e pubblica la scheda intermedia, con le prove ancora da svolgere, oppure chiude la scheda completa per la validazione finale. Segnaposto in prototipo.</span></a></p>

<h2><span class="n">5</span>Altre competenze da verificare</h2>
<h3>Altre unità di competenza della qualificazione</h3>
<ul class="lista">{altre}</ul>
{trasv}
"""
    return pagina(s["qualificazione"], [("FACA", "index.html")],
                  d["titolo"], intestazione_uc(d) + " · Sessione di verifica", corpo, "../")


def genera_indice(sess, uc, quiz):
    blocchi = {}
    for s in sess:
        blocchi.setdefault(s["processo"], []).append(s)
    carte = ""
    for proc, lista in blocchi.items():
        voci = "".join(
            f'<p><a href="sessione/{E(s["uc"])}.html"><b>{E(uc[s["uc"]]["titolo"])}</b></a><br>'
            f'{E(s["qualificazione"])} · EQF {uc[s["uc"]]["eqf"]} · {len(quiz.get(s["uc"], []))} domande · '
            f'{len(s["prove"])} prove pratiche</p>' for s in lista)
        carte += f'<div class="card"><h3>{E(proc)}</h3>{voci}</div>'
    corpo = f"""
<h2><span class="n">▶</span>Avvia una sessione di verifica</h2>
<p>Scegli l'unità di competenza da verificare. Ogni sessione raccoglie, nell'ordine, i documenti della qualificazione, il test scritto sulle conoscenze, le prove pratiche (con strumenti tradizionali o con simulatore) e il collegamento alle altre competenze da verificare.</p>
<div class="grid">{carte}</div>

<h2>Come funziona</h2>
<p>Ogni unità di test verifica una sola abilità o conoscenza di una sola unità di competenza del Repertorio regionale, citandone il testo letterale.
I test scritti servono all'autovalutazione e alla preparazione (fase di identificazione); le prove pratiche si svolgono in presenza davanti all'Organismo valutativo (fase di valutazione).
L'attestazione spetta alla Regione Campania secondo la procedura sperimentale del Servizio di Individuazione e Validazione delle competenze.</p>
<p><a href="documenti.html">Schede regionali delle qualificazioni</a> · <a href="assistente/">REDATTORE-SIV, l’agente di scaffolding</a></p>
"""
    return pagina("Sessioni di verifica delle competenze", [("FACA", "index.html")],
                  "FACA · Verifica delle competenze",
                  "Fondazione Aerospazio Campania Academy. Batterie di test e prove pratiche ancorate al Repertorio regionale delle qualificazioni, per la sperimentazione della procedura SIV della Regione Campania.",
                  corpo)


def genera_documenti(sess, uc):
    righe = ""
    for s in sess:
        d = uc[s["uc"]]
        docs = "<br>".join(f'<a href="{E(x["url"].replace("../", ""))}" target="_blank" rel="noopener">{E(x["titolo"])}</a>' for x in s["documenti"])
        righe += (f"<tr><td><b>{E(s['qualificazione'])}</b><br><span class='meta'>EQF {d['eqf']} · SEP {E(d['sep'])}</span></td>"
                  f"<td>{E(d['titolo'])}</td><td>{docs}</td></tr>")
    corpo = f"""
<p>Le schede del Repertorio regionale (CAPIRE) e dell'Atlante del lavoro INAPP descrivono le qualificazioni, il livello EQF e le unità di competenza su cui si basano i test.
I file in copia locale sono quelli usati per la trascrizione letterale dei descrittori; in caso di differenze fa fede la versione pubblicata dalla Regione.</p>
<table><tr><th>Qualificazione</th><th>Unità di competenza verificata</th><th>Schede da consultare o scaricare</th></tr>{righe}</table>
"""
    return pagina("Documenti delle qualificazioni", [("FACA", "index.html")], "Documenti delle qualificazioni",
                  "Schede CAPIRE e Atlante INAPP delle qualificazioni oggetto di verifica.", corpo)



def genera_assistente():
    dna = open(os.path.join(RADICE, "assistente", "REDATTORE-SIV.md"), encoding="utf-8").read()
    corpo = f"""
<p>REDATTORE-SIV è l’agente di scaffolding che guida Esperti SEP, docenti e progettisti nella scrittura delle unità di test secondo lo standard FACA e la procedura sperimentale SIV. Funziona con il modello di intelligenza artificiale che preferisci: Claude, ChatGPT, Gemini o altri.</p>
<h2><span class="n">1</span>Copia il DNA</h2>
<p>Il DNA è l’insieme delle istruzioni che definiscono il comportamento dell’agente.</p>
<p><button id="copia" class="btn">Copia il DNA</button> <span id="esito" class="meta"></span></p>
<h2><span class="n">2</span>Incollalo nel modello che preferisci</h2>
<ul class="lista">
<li><b>Claude</b>: crea un progetto e incolla il DNA nelle istruzioni del progetto, oppure incollalo come primo messaggio di una nuova chat.</li>
<li><b>ChatGPT</b>: crea un GPT o un progetto e incolla il DNA nelle istruzioni, oppure come primo messaggio.</li>
<li><b>Gemini</b>: crea un Gem e incolla il DNA nelle istruzioni, oppure come primo messaggio.</li>
</ul>
<h2><span class="n">3</span>Allega le fonti</h2>
<p>L’agente lavora solo sulle fonti ufficiali. Scarica il pacchetto e caricane i file nel progetto o nella chat: unità di competenza pilota, schema con esempi e catalogo prove, procedura sperimentale SIV, standard regionali e relazione sull’incubatore laboratoriale.</p>
<p><a class="btn" href="fonti/REDATTORE-SIV_fonti.zip" download>Scarica le fonti (zip)</a></p>
<h2><span class="n">4</span>Chiedi la prima unità</h2>
<p>Per esempio: <i>«Voglio un’unità di test per la UC 3175 sull’abilità A05, la misura con la righetta.»</i> L’agente ti mostrerà il descrittore, proporrà la tipologia, ti farà al massimo due domande alla volta e consegnerà la scheda completa, in stato di bozza, da far validare all’esperto di settore e al TAV.</p>
<h3>Il DNA</h3>
<pre id="dna" style="white-space:pre-wrap;background:#fff;border:1px solid var(--line);border-radius:10px;padding:1rem;font-size:.85rem;max-height:28rem;overflow:auto">{E(dna)}</pre>
<script>
document.getElementById('copia').onclick = async () => {{
  const t = document.getElementById('dna').innerText;
  try {{ await navigator.clipboard.writeText(t); document.getElementById('esito').textContent = 'DNA copiato.'; }}
  catch (e) {{ const r = document.createRange(); r.selectNodeContents(document.getElementById('dna')); const s = window.getSelection(); s.removeAllRanges(); s.addRange(r); document.getElementById('esito').textContent = 'Testo selezionato: copialo con Ctrl+C o tieni premuto sul telefono.'; }}
}};
</script>
<style>.btn {{ display:inline-block; font:inherit; padding:.7rem 1.2rem; border-radius:10px; border:0; background:var(--accent); color:#fff; cursor:pointer; text-decoration:none; }}</style>
"""
    return pagina("REDATTORE-SIV", [("FACA", "index.html")], "REDATTORE-SIV · agente di scaffolding",
                  "Il DNA da incollare nel tuo modello di intelligenza artificiale, con le istruzioni e le fonti.", corpo, "../")


def scrivi(rel, testo):
    p = os.path.join(RADICE, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(testo)


def main():
    uc, sess, quiz = carica()
    sess_per_uc = {s["uc"] for s in sess}
    scrivi("assets/stile.css", CSS.strip() + "\n")
    scrivi("index.html", genera_indice(sess, uc, quiz))
    scrivi("documenti.html", genera_documenti(sess, uc))
    scrivi("assistente/index.html", genera_assistente())
    n_prove = 0
    for s in sess:
        c = s["uc"]
        d = uc[c]
        ids = {a["id"] for a in d["abilita"]}
        for p in s["prove"]:
            mancanti = [a for a in p["abilita"] if a not in ids]
            if mancanti:
                raise SystemExit(f"{p['codice']}: abilità inesistenti {mancanti}")
            scrivi(f"prove/{p['codice']}.html", genera_prova(p, d, s))
            n_prove += 1
        if quiz.get(c):
            scrivi(f"quiz/{c}.html", genera_quiz(c, d, quiz[c], s))
        scrivi(f"esito/{c}.html", genera_esito(s, d, len(quiz.get(c, []))))
        scrivi(f"sessione/{c}.html", genera_sessione(s, d, quiz.get(c, []), uc, sess_per_uc))
        print(f"sessione/{c}.html · {len(quiz.get(c, []))} domande · {len(s['prove'])} prove")
    print(f"index.html, documenti.html, {n_prove} schede di prova")


if __name__ == "__main__":
    main()
