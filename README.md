# FACA · Test per la valutazione delle competenze

Sito: https://enricoviceconte.github.io/FACA/

Repository della Fondazione Aerospazio Campania Academy (FACA) per il modello di competenze e le unità di test usate nel Servizio regionale di Individuazione e Validazione delle competenze (SIV) della Regione Campania.

## Principio

Ogni unità di test verifica **un solo descrittore** (un'abilità o una conoscenza) di **una sola unità di competenza (UC)** del Repertorio regionale dei titoli e delle qualificazioni (RRTQ). Il descrittore è riportato alla lettera dalla scheda regionale. La batteria di test non è fissa: l'Organismo valutativo la compone sui gap di ciascun candidato.

## Processi della sperimentazione

1. Lavorazioni su macchine utensili a controllo numerico
2. Montaggio e collaudo di schede e apparati elettronici (radar e radiofrequenza)
3. Saldatura
4. Assemblaggi aeronautici
5. Metrologia e controllo dimensionale (trasversale)

## Struttura

| Cartella | Contenuto |
| --- | --- |
| `modello/` | Profili FACA per processo (`profili.yaml`) e schede delle UC trascritte dal RRTQ (`uc/`) |
| `unita/` | Una cartella per UC, un file YAML per unità di test |
| `schema/` | Regole formali della scheda dell'unità di test |
| `strumenti/` | Programmi di controllo delle schede e di generazione dei quiz |
| `quiz/` | Pagine HTML generate, pubblicate su GitHub Pages |
| `assistente/` | DNA dell'assistente AI REDATTORE-SIV |
| `docs/` | Manuale e documenti di progetto |

## Codifica delle unità di test

`FACA-<codice UC>-<A|C><nn>-<Q|C|P|D><nn>`

A = abilità, C = conoscenza; Q = quiz, C = colloquio tecnico, P = prova pratica, D = descrizione tecnica.
Esempio: `FACA-3736-C04-Q01`.

## Stato delle unità

`bozza` → `validata` (dopo la revisione dell'esperto di settore e del TAV e la prova pilota) → `ritirata`.

## Fonti

- Procedura operativa sperimentale SIV, Allegato A (Regione Campania; decreto di approvazione in preparazione)
- Repertorio dei titoli e delle qualificazioni della Regione Campania: https://capire.regione.campania.it/rrtq/
- Atlante del lavoro e delle qualificazioni, INAPP: https://atlantelavoro.inapp.org/
