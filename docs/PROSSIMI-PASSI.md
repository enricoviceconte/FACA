# Prossimi passi · aggiornato al 16 dicembre 2026

## Fatto

- WP0 — Repository creato e impostato: README, struttura delle cartelle, profili per processo (`modello/profili.yaml`), DNA dell'assistente (`assistente/REDATTORE-SIV.md`), pagina di ingresso (`index.html`).
- WP1 (in parte) — Tre schede UC del controllo numerico trascritte dall'Atlante: `modello/uc/ATL14519.yaml` (UC pilota a CN), `ATL14550.yaml` (approntamento), `ATL14540.yaml` (controllo conformità).
- WP2 — Schema della scheda (`schema/unita.schema.yaml`) e programma di controllo (`strumenti/controlla.py`): oggi segnala 0 errori e 23 avvisi, tutti per descrittori troncati o codici regionali mancanti.
- Due unità di test d'esempio, in bozza: `unita/ATL14519/FACA-ATL14519-C02-Q01.yaml` (CNC, funzione G01) e `unita/3736/FACA-3736-C04-Q01.yaml` (radar).

## Sito pubblicato

GitHub Pages è attivo: https://enricoviceconte.github.io/FACA/ (il nome del repository è «FACA», in maiuscolo, e l'indirizzo distingue maiuscole e minuscole).

## WP1 · Stato della trascrizione delle UC pilota

| UC | Processo | Stato |
| --- | --- | --- |
| ATL14519 Esecuzione delle lavorazioni su macchine utensili a CN | P1 | Trascritta alla lettera (Atlante) |
| 3736 Collaudo delle unità a radiofrequenza di un sistema radar | P2 | Trascritta alla lettera (Atlante) |
| 581 Saldatura manuale PTH-SMD di componenti elettrici | P2 | Trascritta alla lettera (Atlante) |
| ATL30777 Esecuzione delle operazioni di saldatura con attrezzature tradizionali | P3 | Trascritta alla lettera (Atlante) |
| 3175 Cura delle lavorazioni di assemblaggio e montaggio | P4 | Trascritta alla lettera (PDF CAPIRE SF 175), con performance da osservare |
| 559 Collaudo di pezzi e particolari meccanici aeronautici | T1 | Trascritta alla lettera (PDF CAPIRE SF 520), con performance da osservare |

Restano da acquisire i codici regionali delle UC ATL* e la «performance da osservare» di ogni UC (presente solo nei PDF CAPIRE).

## Da inviare (Claude prepara le bozze, Enrico invia)

8. Mail ad Anna Ferraro: standard CSSC di Operatore macchine a controllo numerico e Operatore strutturista aeronautico.
9. Mail a FACA: nomi dell'esperto di settore SEP 10 e del TAV per la validazione.
10. Domanda a Castello: il Weld-VR è di FACA o di MA.ME.?

## Poi

- WP3: progetto Claude «REDATTORE-SIV».
- WP4: quiz delle sei UC pilota (circa 10 per UC) e una prova pratica per processo.
- WP5: generatore delle pagine quiz e pubblicazione.
- WP6–WP8: validazione, manuale, consegna.

## Come si controllano le schede

Dalla cartella principale del repository: `python3 strumenti/controlla.py`
