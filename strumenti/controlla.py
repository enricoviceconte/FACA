#!/usr/bin/env python3
"""Controllo delle schede FACA.

Verifica le schede delle unità di competenza (modello/uc/*.yaml) e delle unità di test (unita/**/*.yaml)
secondo lo standard FACA:
- campi obbligatori presenti;
- un'unità verifica un solo descrittore, che deve esistere nella UC citata, con testo identico;
- coerenza tipologia/descrittore (conoscenza -> Q o C; abilità -> P o D);
- prova pratica solo in presenza; quiz con risposta corretta, 3 distrattori e spiegazione;
- stato "validata" solo con le validazioni di esperto, TAV ed esito pilota.

Uso:  python3 strumenti/controlla.py        (dalla cartella principale del repository)
Esce con codice 1 se trova errori.
"""
import glob
import os
import re
import sys

import yaml

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODICE = re.compile(r"^FACA-(?P<uc>[A-Za-z0-9]+)-(?P<tipo_d>[AC])(?P<n_d>\d{2})-(?P<tipo>[QCPD])(?P<n>\d{2})$")

errori, avvisi = [], []


def err(f, msg):
    errori.append(f"ERRORE  {os.path.relpath(f, RADICE)}: {msg}")


def avv(f, msg):
    avvisi.append(f"AVVISO  {os.path.relpath(f, RADICE)}: {msg}")


def vuoto(v):
    return v is None or (isinstance(v, (str, list, dict)) and len(v) == 0)


# --- Unità di competenza -------------------------------------------------------
uc = {}
for f in sorted(glob.glob(os.path.join(RADICE, "modello", "uc", "*.yaml"))):
    d = yaml.safe_load(open(f, encoding="utf-8")) or {}
    for campo in ("codice", "titolo", "eqf", "sep", "fonte", "conoscenze", "abilita"):
        if vuoto(d.get(campo)):
            err(f, f"campo obbligatorio mancante: {campo}")
    descr = {}
    for tipo in ("conoscenze", "abilita"):
        for voce in d.get(tipo) or []:
            descr[voce["id"]] = voce
            if not voce.get("completo", True):
                avv(f, f"{voce['id']} troncato, da completare sulla scheda regionale")
    if d.get("codice_regionale") in (None, ""):
        avv(f, "codice regionale della UC non ancora acquisito")
    if d.get("codice"):
        uc[str(d["codice"])] = {"dati": d, "descrittori": descr}
    for alias in [d.get("codice_regionale")]:
        if alias:
            uc[str(alias)] = {"dati": d, "descrittori": descr}

# --- Unità di test ----------------------------------------------------------------
n_unita = 0
for f in sorted(glob.glob(os.path.join(RADICE, "unita", "**", "*.yaml"), recursive=True)):
    n_unita += 1
    d = yaml.safe_load(open(f, encoding="utf-8")) or {}
    for campo in ("codice", "versione", "stato", "autore", "data", "ancoraggio", "uso_siv", "stimolo", "esito", "evidenza"):
        if campo not in d:
            err(f, f"campo obbligatorio mancante: {campo}")
    m = CODICE.match(str(d.get("codice", "")))
    if not m:
        err(f, "codice non conforme a FACA-<UC>-<A|C><nn>-<Q|C|P|D><nn>")
        continue
    if os.path.splitext(os.path.basename(f))[0] != d["codice"]:
        err(f, "il nome del file deve coincidere con il codice")
    a = d.get("ancoraggio") or {}
    u = d.get("uso_siv") or {}
    s = d.get("stimolo") or {}
    e = d.get("esito") or {}
    ev = d.get("evidenza") or {}

    if d.get("stato") not in ("bozza", "validata", "ritirata"):
        err(f, "stato non ammesso")
    if str(a.get("uc_codice")) != m["uc"]:
        err(f, "uc_codice diverso da quello nel codice dell'unità")

    # Descrittore esistente e identico
    rif = uc.get(m["uc"])
    id_descr = f"{m['tipo_d']}{m['n_d']}"
    tipo_descr = "conoscenza" if m["tipo_d"] == "C" else "abilita"
    if a.get("descrittore_tipo") != tipo_descr:
        err(f, f"descrittore_tipo deve essere '{tipo_descr}'")
    if rif is None:
        avv(f, f"UC {m['uc']} non ancora presente in modello/uc/: descrittore non verificabile")
    else:
        voce = rif["descrittori"].get(id_descr)
        if voce is None:
            err(f, f"il descrittore {id_descr} non esiste nella UC {m['uc']}")
        elif (a.get("descrittore_testo") or "").strip() != voce["testo"].strip():
            err(f, f"descrittore_testo diverso dal testo regionale di {id_descr}")

    # Tipologia coerente
    tipo = m["tipo"]
    if u.get("tipologia") != tipo:
        err(f, "tipologia diversa da quella nel codice")
    if tipo_descr == "conoscenza" and tipo not in "QC":
        err(f, "una conoscenza si verifica con Q o C")
    if tipo_descr == "abilita" and tipo not in "PD":
        err(f, "un'abilità si verifica con P o D")
    if tipo == "P" and u.get("modalita") != "presenza":
        err(f, "la prova pratica si svolge in presenza")
    if tipo == "P" and vuoto(s.get("variante_descrizione_tecnica")):
        err(f, "la prova pratica deve prevedere la variante a descrizione tecnica")
    if vuoto(s.get("consegna")):
        err(f, "consegna mancante")

    # Esito
    if tipo == "Q":
        if vuoto(e.get("risposta_corretta")):
            err(f, "quiz senza risposta corretta")
        if len(e.get("distrattori") or []) != 3:
            err(f, "il quiz richiede esattamente 3 distrattori")
        if vuoto(e.get("spiegazione")):
            err(f, "quiz senza spiegazione")
    else:
        livelli = e.get("livelli") or {}
        for liv in ("minimo", "medio", "massimo"):
            if vuoto(livelli.get(liv)):
                err(f, f"livello '{liv}' non descritto")
        if vuoto(e.get("soglia")):
            err(f, "soglia di idoneità mancante")
    if tipo == "P" and vuoto(ev.get("sicurezza")):
        err(f, "norme di sicurezza mancanti")

    # Validazione
    if d.get("stato") == "validata":
        for campo in ("validazione_esperto", "validazione_tav", "esito_pilota"):
            if vuoto(ev.get(campo)):
                err(f, f"stato 'validata' senza {campo}")

# --- Rapporto ----------------------------------------------------------------------
print(f"UC lette: {len({id(v['dati']) for v in uc.values()})} · unità di test lette: {n_unita}")
for r in avvisi:
    print(r)
for r in errori:
    print(r)
print(f"\n{len(errori)} errori, {len(avvisi)} avvisi")
sys.exit(1 if errori else 0)
