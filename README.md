# JARVIS

JARVIS è un assistente personale desktop modulare per Windows, sviluppato con Python 3.12+ e PyQt6.

## Stato attuale

La prima fase include:

- finestra desktop navigabile con tema scuro;
- sezioni Generale, Personale, Calendario e Impostazioni;
- configurazione persistente in `%LOCALAPPDATA%/JARVIS/settings.json`;
- chiave API letta esclusivamente dalla variabile d'ambiente `JARVIS_AI_API_KEY`;
- logging locale in `%LOCALAPPDATA%/JARVIS/jarvis.log`;
- struttura modulare predisposta per database, AI, memoria e strumenti.
- database SQLite persistente con repository per attività, note, promemoria e calendario;
- gestione GUI completa delle attività, note, promemoria e appuntamenti;
- notifiche desktop periodiche per i promemoria scaduti.

## Installazione

Con Python 3.12 o superiore:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pip install -e .
```

Copia `.env.example` in `.env` e configura localmente le impostazioni. Non inserire credenziali nei file versionati.

## Avvio

```powershell
python app.py
```

oppure:

```powershell
jarvis
```

Su Linux, i test possono usare Qt offscreen:

```bash
QT_QPA_PLATFORM=offscreen pytest
```

## Test

```powershell
python -m pytest
```

La suite copre configurazione, persistenza SQLite, CRUD personale, promemoria e calendario.

## Prossimi passaggi

1. Database SQLite e repository per attività, note, promemoria e calendario.
2. Provider AI OpenAI-compatible e chat asincrona.
3. Memoria persistente e Tool Registry.
4. Stabilizzazione, test estesi e documentazione operativa.