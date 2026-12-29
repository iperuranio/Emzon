<p align="center"><img src="packaging/icon.png" width="104" alt=""></p>
<h1 align="center">Emzon</h1>
<p align="center">Apri una clip di gioco, togli quello che non serve, salvala. In pochi secondi.</p>
<p align="center"><a href="https://github.com/iperuranio/Emzon/releases/latest/download/Emzon-Setup.exe"><b>Scarica Emzon per Windows</b></a></p>
<p align="center"><a href="https://emzon.metessi.dev/">Prova a tagliare una clip sul sito</a></p>
<p align="center">Italiano &nbsp;&nbsp;&nbsp; <a href="README.en.md">English</a></p>

![La finestra di Emzon: il video in alto, sotto la timeline con la parte da tenere fra due linee viola](docs/images/main.webp)

Le registrazioni di NVIDIA ShadowPlay durano minuti, ma quello che vuoi tenere sono gli ultimi secondi. Emzon apre la clip con la testina già a 30 secondi dalla fine, taglia testa e coda con un tasto ciascuna e salva in sottofondo, così passi subito alla clip successiva.

## Come funziona

![Dal file intero allo zoom sul finale, poi il taglio della testa, quello della coda e il salvataggio](docs/images/cut.webp)

1. Trascina nella finestra una clip o una cartella.
2. Gira la rotella sul punto che ti interessa: la timeline si ingrandisce attorno al cursore.
3. `Q` toglie tutto quello che c'è prima della testina, `W` tutto quello che c'è dopo.
4. `Invio` salva il video, `A` solo l'audio.

## Cosa fa

- **Taglio al fotogramma.** Il video salvato comincia e finisce esattamente dove hai messo i tagli. Le linee di taglio si trascinano, e il fotogramma sotto si vede nel video.
- **Tutte le tracce audio insieme.** Gioco e microfono, che ShadowPlay registra separati, si sentono insieme, ognuno con il suo volume. Nel file salvato diventano una traccia sola, mescolata come la senti.
- **Solo l'audio, se serve.** MP3, WAV o OGG, per esempio per una soundboard.
- **Una coda per i salvataggi.** L'encoding usa NVENC della scheda NVIDIA, o la CPU se NVENC non c'è, e intanto continui a lavorare.
- **L'originale resta com'è.** La copia va accanto all'originale con `_edited` nel nome; da `.webm` e `.avi` esce un `.mp4`. Nelle impostazioni puoi scegliere una cartella fissa, oppure di sostituire l'originale, che finisce nel Cestino.
- **Anteprima leggera.** Per le clip pesanti la riproduzione può girare a metà risoluzione. Il file salvato parte sempre dall'originale.
- **Nessun account e nessuna connessione.** I video restano sul tuo computer.

### Tutta la cartella a portata di mano

![Il pannello della cartella: i dati della clip aperta e un fotogramma di ogni clip](docs/images/folder.webp)

Il pulsante accanto ad `Apri` mostra i dati della clip aperta e un fotogramma di ogni clip della cartella, dalla più recente. `PagSu` e `PagGiù` passano da una all'altra, e i tagli già fatti restano dove li hai lasciati finché Emzon è aperto.

### Anche i file audio

![La finestra con un suono aperto: l'onda è alta quanto la finestra, con la parte da tenere fra due linee viola](docs/images/sound.webp)

Un file solo audio si apre allo stesso modo: l'onda prende il posto del video, `Q` e `W` tagliano, `Invio` salva nel formato scelto nelle impostazioni.

### I salvataggi in coda

![La coda di rendering: un audio già salvato e un video in corso](docs/images/queue.webp)

Ogni salvataggio finisce in coda con il suo avanzamento. Quando è pronto, un pulsante lo mostra nella cartella.

## Tasti

| Tasto | Azione |
| --- | --- |
| `Spazio` | Riproduci o ferma |
| `Q` | Taglia tutto prima della testina |
| `W` | Taglia tutto dopo la testina |
| `Invio` | Salva il video, o l'audio di un file che ha solo quello |
| `A` | Salva solo l'audio |
| `←` `→` | Indietro o avanti di 1 secondo |
| `Maiusc` + `←` `→` | Indietro o avanti di un fotogramma |
| `F` | Inquadra la selezione, di nuovo per tutto il file |
| `PagSu` `PagGiù` | Clip precedente o successiva |
| `1` … `9` | Silenzia o riattiva una traccia |
| `Ctrl` + `O` | Apri un file |
| `Ctrl` + `Maiusc` + `O` | Apri una cartella |

## Mouse sulla timeline

| Gesto | Azione |
| --- | --- |
| Clic | Sposta la testina, senza avviare la riproduzione |
| Trascina | Scorri il video |
| Rotella | Ingrandisci o riduci attorno al cursore |
| `Maiusc` + rotella, o trascina con la rotella premuta | Sposta la vista |
| Trascina una linea di taglio | Sposta il taglio |
| Tasto destro su una linea di taglio | Togli il taglio |

## Installazione

Serve Windows 10 o 11 a 64 bit. Per l'encoding hardware, una scheda NVIDIA. L'interfaccia è in italiano.

1. Scarica [`Emzon-Setup.exe`](https://github.com/iperuranio/Emzon/releases/latest/download/Emzon-Setup.exe) e avvialo. Si installa per il tuo utente, senza permessi di amministratore.
2. Windows può avvisare che l'app non è riconosciuta, perché non è firmata: scegli **Ulteriori informazioni**, poi **Esegui comunque**.

Emzon compare nel menu Start e in **Apri con** per i video e i file audio. Per aggiornarlo avvia il Setup della nuova versione, per toglierlo usa le Impostazioni di Windows.

Per usarlo senza installarlo scarica [`Emzon-win-x64.zip`](https://github.com/iperuranio/Emzon/releases/latest/download/Emzon-win-x64.zip), estrailo in una cartella e avvia `Emzon.exe`.

Apre i video `.mp4`, `.mkv`, `.mov`, `.m4v`, `.webm` e `.avi`, e i file audio `.mp3`, `.wav`, `.ogg`, `.opus`, `.flac`, `.m4a` e `.aiff`.

## Sviluppo

Emzon è scritto in Python con PySide6, libmpv e FFmpeg. Serve Python 3.12 o successivo.

```
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m emzon
.venv/bin/python -m pytest
```

In sviluppo FFmpeg, FFprobe e libmpv sono quelli del sistema: `brew install ffmpeg mpv` su macOS, `apt install python3-venv ffmpeg libmpv2` su Debian. La versione per Windows ne include copie a versione bloccata. L'architettura è in [`docs/architecture.md`](docs/architecture.md), le regole dell'interfaccia in [`docs/design.md`](docs/design.md).

## Licenza

GPL-3.0: vedi [`LICENSE`](LICENSE) e [`THIRD_PARTY.md`](THIRD_PARTY.md). Il gioco nelle immagini non esiste: è una clip generata per provare Emzon.
