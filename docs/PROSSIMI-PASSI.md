# Prossimi passi · aggiornato al 14 dicembre 2026

## Fatto

- WP0 — Repository creato e impostato: README, struttura delle cartelle, profili per processo (`modello/profili.yaml`), DNA dell'assistente (`assistente/REDATTORE-SIV.md`), pagina di ingresso (`index.html`).
- WP1 (in parte) — Tre schede UC del controllo numerico trascritte dall'Atlante: `modello/uc/ATL14519.yaml` (UC pilota a CN), `ATL14550.yaml` (approntamento), `ATL14540.yaml` (controllo conformità).
- WP2 — Schema della scheda (`schema/unita.schema.yaml`) e programma di controllo (`strumenti/controlla.py`): oggi segnala 0 errori e 23 avvisi, tutti per descrittori troncati o codici regionali mancanti.
- Due unità di test d'esempio, in bozza: `unita/ATL14519/FACA-ATL14519-C02-Q01.yaml` (CNC, funzione G01) e `unita/3736/FACA-3736-C04-Q01.yaml` (radar).

## Da fare su GitHub (Enrico, 5 minuti)

1. Aprire https://github.com/enricoviceconte/faca/settings/pages
2. Alla voce **Source** scegliere **Deploy from a branch**.
3. In **Branch** scegliere **main** e la cartella **/ (root)**, poi **Save**.
4. Dopo 2-3 minuti verificare che si apra https://enricoviceconte.github.io/faca/

## Da fare con Chrome acceso sul computer (Claude, con Enrico presente)

5. Completare alla lettera i descrittori troncati delle tre UC CN (Atlante INAPP).
6. Trascrivere da CAPIRE le altre UC pilota: 3736 (radar, SP 137), 581 (saldatura PTH-SMD, SF 480), 3175 (assemblaggio aeronautico, SF 175), 559 (collaudo meccanico, SF 520) e la UC di saldatura dei metalli (Atlante, Operatore di saldatura).
7. Recuperare i codici regionali delle UC CN su CAPIRE.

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
