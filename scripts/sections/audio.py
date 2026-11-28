from _lib import sec, write, prov

# ---------- Audio-Konverter ----------
A = 'Audiokonverter'
write('audiokonverter',
 sec('audiokonverter','bedienung','mehrere-dateien','/audiokonverter/app',
  ('Mehrere Audiodateien auf einmal umwandeln', ['mehrere dateien','ordner','zip','mp3','umwandeln','konvertieren','herunterladen'],
   '''1. Öffnen Sie den Audio-Konverter.
2. Klicken Sie auf „Dateien wählen“ oder „Ordner wählen“, oder ziehen Sie die Dateien in das Upload-Feld. Auch ein ZIP-Archiv mit Audiodateien ist möglich; es wird automatisch entpackt.
3. Wählen Sie unter „Einstellungen“ das „Format“ (zum Beispiel MP3) und die „Qualität“ (Niedrig, Mittel, Hoch, Maximum).
4. Klicken Sie auf „Konvertieren“. Mit „Abbrechen“ stoppen Sie den Vorgang.
5. Laden Sie die Ergebnisse einzeln mit „Download“, alle mit „Alle laden“ oder gesammelt mit „ZIP Download“ herunter.'''),
  ('Convert several audio files at once', ['multiple files','folder','zip','mp3','convert','download'],
   '''1. Open the Audio Converter.
2. Click “Choose files” or “Choose folder”, or drop the files onto the upload area. A ZIP archive with audio files also works; it is unpacked automatically.
3. Under settings, pick the “Format” (for example MP3) and the “Quality”.
4. Click “Convert”. “Cancel” stops the process.
5. Download the results one by one with “Download”, all at once with “Download All”, or bundled with “ZIP Download”.'''),
  prov(A,'src/locales/de.ts:14-17,38-78','src/locales/en.ts:16-19,41-76','src/components/ConversionSettings.vue:12-20'))
 + sec('audiokonverter','ueberblick','formate','/audiokonverter/',
  ('Welche Formate kann der Audio-Konverter?', ['formate','eingabe','ausgabe','mp3','wav','flac','ogg','aac','m4a','opus','aiff','wma','webm'],
   '''Eingabe: MP3, WAV, FLAC, OGG, AAC, M4A, OPUS, AIFF, WMA und WEBM (zum Beispiel Browser-Aufnahmen) sowie ZIP-Archive mit solchen Dateien.
Ausgabe: MP3, WAV, FLAC, OGG, AAC, M4A, OPUS, AIFF und WMA.
Die „Qualität“ wählen Sie in vier Stufen: Niedrig, Mittel, Hoch, Maximum. Verlustfreie Formate wie WAV, FLAC und AIFF eignen sich für Bearbeitung und Archiv, MP3 für maximale Kompatibilität.'''),
  ('Which formats does the Audio Converter support?', ['formats','input','output','mp3','wav','flac','ogg','aac','m4a','opus','aiff','wma','webm'],
   '''Input: MP3, WAV, FLAC, OGG, AAC, M4A, OPUS, AIFF, WMA and WEBM (for example browser recordings), plus ZIP archives containing such files.
Output: MP3, WAV, FLAC, OGG, AAC, M4A, OPUS, AIFF and WMA.
You choose the “Quality” in four levels. Lossless formats such as WAV, FLAC and AIFF suit editing and archiving; MP3 offers the widest compatibility.'''),
  prov(A,'src/components/FileUpload.vue:14','src/components/ConversionSettings.vue:12-20','src/locales/de.ts:15,51-57','src/locales/en.ts:195-197'))
 + sec('audiokonverter','technik','verarbeitung','/audiokonverter/',
  ('Wo werden meine Audiodateien verarbeitet? Größenlimits', ['upload','hochgeladen','server','browser','lokal','datenschutz','größe','limit','300 mb','gelöscht'],
   '''Der Audio-Konverter arbeitet gemischt:
- Dateien bis 20 MB werden direkt in Ihrem Browser umgewandelt und nicht hochgeladen. In der Dateiliste steht dann „Lokal“.
- Größere Dateien werden zur Umwandlung auf den KodiniTools-Server übertragen; in der Liste steht dann „Server“. Auch wenn die Umwandlung im Browser auf Ihrem Gerät nicht starten kann, übernimmt der Server.
- Auf dem Server wird die Originaldatei nach der Umwandlung gelöscht, das Ergebnis spätestens nach 6 Stunden automatisch entfernt.
Limits: höchstens 300 MB pro Datei; ZIP-Archive höchstens 500 MB, 1.000 Einträge und 2 GB entpackt.'''),
  ('Where are my audio files processed? Size limits', ['upload','uploaded','server','browser','local','privacy','size','limit','300 mb','deleted'],
   '''The Audio Converter works in two ways:
- Files up to 20 MB are converted right in your browser and are not uploaded. The file list then shows “Local”.
- Larger files are sent to the KodiniTools server for conversion; the list then shows “Server”. The server also takes over if browser conversion cannot start on your device.
- On the server, the original is deleted after conversion and the result is removed automatically after 6 hours at the latest.
Limits: up to 300 MB per file; ZIP archives up to 500 MB, 1,000 entries and 2 GB unpacked.'''),
  prov(A,'src/services/WasmAudioService.ts:7,23','src/stores/audioStore.ts:103','src/utils/audioFiles.ts:2','src/utils/unzipAudio.ts:21-25','backend/server.js:53-58,376-382,496-509','src/locales/de.ts:95','src/locales/en.ts:97-98'),
  facts=['audiokonverter.max_file_mb','audiokonverter.local_threshold_mb','audiokonverter.result_ttl_h'],
  note='6 h ist Code-Standard (per Umgebungsvariable änderbar). Laut Kodini 2026-11-28 vorläufig so nennen, später mit Server abgleichen.')
 + sec('audiokonverter','fehler','meldungen','/audiokonverter/app',
  ('Fehlermeldungen im Audio-Konverter', ['fehler','zu groß','archiv','zip','nicht unterstützt','verschlüsselt'],
   '''- „Zu groß (max. 300MB)“: Die Datei überschreitet 300 MB. Teilen Sie die Aufnahme oder verwenden Sie ein komprimiertes Format.
- „Archiv zu groß (max. 500MB)“ oder „Archiv enthält zu viele Einträge (max. 1000)“: Teilen Sie das ZIP-Archiv in mehrere kleinere auf.
- „Kein gültiges oder ein verschlüsseltes ZIP-Archiv“: Passwortgeschützte ZIP-Dateien werden nicht unterstützt; entpacken Sie die Dateien vorher selbst.
- „Enthält keine unterstützten Audiodateien“: Im Archiv liegen keine Dateien in einem der unterstützten Formate.'''),
  ('Error messages in the Audio Converter', ['error','too large','archive','zip','not supported','encrypted'],
   '''- “Too large (max. 300MB)”: the file exceeds 300 MB. Split the recording or use a compressed format.
- “Archive too large (max. 500MB)” or “Archive has too many entries (max. 1000)”: split the ZIP archive into smaller ones.
- “Not a valid ZIP archive, or it is encrypted”: password-protected ZIP files are not supported; unpack the files yourself first.
- “Contains no supported audio files”: the archive contains no files in a supported format.'''),
  prov(A,'src/locales/de.ts:22-30,120','src/locales/en.ts:122'),
  facts=['audiokonverter.max_file_mb'])
)

# ---------- MP3-Konverter ----------
M = 'MP3-Konverter'
write('mp3-konverter',
 sec('mp3-konverter','bedienung','umwandeln','/mp3konverter/app/',
  ('Audiodateien in MP3 umwandeln', ['mp3','umwandeln','konvertieren','bitrate','aac','speichern'],
   '''1. Öffnen Sie den MP3-Konverter.
2. Klicken Sie auf „Dateien auswählen“ oder ziehen Sie Audiodateien in das Feld.
3. Wählen Sie unter „Konvertierungsoptionen“ den „Audio-Codec:“ (MP3 oder AAC) und die „Bitrate:“ (128, 192, 256 oder 320 kbps; voreingestellt sind 192 kbps).
4. Klicken Sie auf „Konvertieren“.
5. Klicken Sie bei der fertigen Datei auf „Speichern“, um Dateiname und Speicherort selbst zu wählen.'''),
  ('Convert audio files to MP3', ['mp3','convert','bitrate','aac','save'],
   '''1. Open the MP3 Converter.
2. Click “Select Files” or drag audio files into the area.
3. Under the conversion options, choose the “Audio Codec:” (MP3 or AAC) and the “Bitrate:” (128, 192, 256 or 320 kbps; 192 kbps is preset).
4. Click “Convert”.
5. Click “Save” next to the finished file to choose the file name and location yourself.'''),
  prov(M,'src/locales/de.json:32-81','src/locales/en.json','src/stores/converter.js:14-15','src/components/ConversionOptions.vue:21-45'))
 + sec('mp3-konverter','technik','verarbeitung','/mp3konverter/',
  ('Wo wird beim MP3-Konverter umgewandelt? Wie groß darf eine Datei sein?', ['upload','server','hochgeladen','größe','limit','100 mb','gelöscht','datenschutz'],
   '''Der MP3-Konverter wandelt auf dem KodiniTools-Server um. Ihre Dateien werden dafür hochgeladen.
- Pro Datei sind bis zu 100 MB vorgesehen.
- Eingabeformate: MP3, WAV, OGG, M4A, FLAC, AAC und WMA.
- Das Ergebnis wird vom Server gelöscht, sobald Sie es speichern; nicht gespeicherte Ergebnisse werden nach 60 Minuten automatisch entfernt.
Wenn Ihre Dateien Ihr Gerät nicht verlassen sollen: Der Audio-Konverter wandelt Dateien bis 20 MB direkt im Browser um.'''),
  ('Where does the MP3 Converter convert? How large can a file be?', ['upload','server','uploaded','size','limit','100 mb','deleted','privacy'],
   '''The MP3 Converter converts on the KodiniTools server, so your files are uploaded.
- Files of up to 100 MB each are supported.
- Input formats: MP3, WAV, OGG, M4A, FLAC, AAC and WMA.
- The result is deleted from the server as soon as you save it; unsaved results are removed automatically after 60 minutes.
If your files should not leave your device: the Audio Converter converts files up to 20 MB right in the browser.'''),
  prov(M,'src/stores/converter.js:103,116-118,322','backend/server.js:42-44','src/locales/de.json:36'),
  facts=['mp3-konverter.ui_limit','mp3-konverter.result_ttl_min','audiokonverter.local_threshold_mb'],
  note='100 MB = sichere Angabe laut Kodini 2026-11-28 (Server technisch 300 MB). Browser-Konvertierung angekündigt: Abschnitt anpassen, sobald live.')
)

# ---------- Audio-Schneider ----------
C = 'Audio-Cutter'
write('audio-cutter',
 sec('audio-cutter','bedienung','schneiden','/audio-cutter/app',
  ('Einen Teil einer Audiodatei ausschneiden', ['schneiden','kürzen','ausschneiden','auswahl','exportieren','trimmen'],
   '''1. Öffnen Sie den Audio-Schneider und ziehen Sie eine Datei in das Feld, klicken Sie auf „auswählen“ oder fügen Sie sie mit Strg+V ein.
2. Markieren Sie den Bereich in der Wellenform oder geben Sie Start und Ende als Zeit ein (Minuten:Sekunden.Millisekunden).
3. Wählen Sie „Auswahl behalten“ (nur den Bereich behalten) oder „Auswahl entfernen“ (Bereich löschen, Rest verbinden).
4. Klicken Sie auf „Schneiden“. Sie können mehrmals schneiden und Schritte rückgängig machen.
5. Klicken Sie auf „Exportieren“ und danach auf „{Dateiname} herunterladen“.
Hinweis „Erst schneiden, dann exportieren.“: Es wurde noch kein Schnitt ausgeführt.'''),
  ('Cut a part out of an audio file', ['cut','trim','selection','export','shorten'],
   '''1. Open the Audio Cutter and drop a file onto the area, click “browse” or paste it with Ctrl+V.
2. Mark the range in the waveform or enter start and end as a time (minutes:seconds.milliseconds).
3. Choose “Keep selection” (keep only the range) or “Remove selection” (delete the range and join the rest).
4. Click “Cut”. You can cut several times and undo steps.
5. Click “Export”, then “Download {file name}”.
The note “Cut first, then export.” means no cut has been made yet.'''),
  prov(C,'src/i18n/locales/de.ts:57,139-152','src/i18n/locales/en.ts'))
 + sec('audio-cutter','technik','verarbeitung','/audio-cutter/',
  ('Wird beim Audio-Schneider etwas hochgeladen? Welche Formate?', ['upload','browser','server','lokal','formate','wav','mp3','flac','ogg','größe'],
   '''Standardmäßig schneidet der Audio-Schneider sample-genau direkt in Ihrem Browser, ohne Upload.
- Export im Browser: WAV (16 Bit, 24 Bit oder 32 Bit Float), MP3 (voreingestellt 192 kbps) und FLAC. AAC (M4A) und Opus (WebM) nur, wenn Ihr Browser die nötige Kodierung unterstützt.
- Für manche Formate wie OGG gibt es einen Server-Modus. Dabei wird die Datei auf den KodiniTools-Server übertragen (bis 300 MB) und nach der Verarbeitung sofort gelöscht. Die Meldung „Dieses Format ist nur im Server-Modus verfügbar.“ weist darauf hin.
Im Browser-Modus hängt die mögliche Dateigröße vom Arbeitsspeicher Ihres Geräts ab.'''),
  ('Does the Audio Cutter upload anything? Which formats?', ['upload','browser','server','local','formats','wav','mp3','flac','ogg','size'],
   '''By default the Audio Cutter cuts sample-accurately right in your browser, without an upload.
- Export in the browser: WAV (16-bit, 24-bit or 32-bit float), MP3 (192 kbps preset) and FLAC. AAC (M4A) and Opus (WebM) only if your browser supports the required encoding.
- For some formats such as OGG there is a server mode. The file is then sent to the KodiniTools server (up to 300 MB) and deleted right after processing.
In browser mode, the possible file size depends on your device's memory.'''),
  prov(C,'src/stores/audioCutter.ts:57-65','server/index.js:17,76','src/i18n/locales/de.ts:59,173-189','README.md'),
  facts=['audio-cutter.server_max_mb'])
)

# ---------- Audio-Normalizer ----------
N = 'Audio-Normalizer'
write('audio-normalizer',
 sec('audio-normalizer','bedienung','lautstaerke','/audionormalisierer/app',
  ('Lautstärke mehrerer Audiodateien angleichen', ['normalisieren','lautstärke','angleichen','lufs','rms','db','exportieren'],
   '''1. Öffnen Sie den Audio-Normalizer und klicken Sie auf „Dateien auswählen“ oder „Ordner auswählen“.
2. Wählen Sie ein Verfahren: „RMS anwenden“, „dB anwenden“, „EBU R128 (-23 LUFS)“ oder eine Vorlage, etwa für Spotify/YouTube (-14 LUFS), Apple Music (-16 LUFS), Podcast (-16 LUFS), Hörbuch (-19 LUFS) oder Rundfunk (-23 LUFS). Bestätigen Sie mit „Anwenden“.
3. Hören Sie das Ergebnis an; Änderungen lassen sich rückgängig machen.
4. Speichern Sie mit „Exportieren“ oder alle bearbeiteten Dateien auf einmal mit „Bearbeitete exportieren (ZIP)“.'''),
  ('Even out the loudness of several audio files', ['normalize','loudness','volume','lufs','rms','db','export'],
   '''1. Open the Audio Normalizer and click “Select Files” or “Select Folder”.
2. Choose a method: “Apply RMS”, “Apply dB”, “EBU R128 (-23 LUFS)” or a preset, for example for Spotify/YouTube (-14 LUFS), Apple Music (-16 LUFS), podcasts (-16 LUFS), audiobooks (-19 LUFS) or broadcast (-23 LUFS).
3. Listen to the result; changes can be undone.
4. Save with “Export”, or all processed files at once with “Export Processed (ZIP)”.'''),
  prov(N,'src/locales/de.json','src/locales/en.json','src/data/presets.ts','src/utils/history.ts:30-33'))
 + sec('audio-normalizer','technik','verarbeitung','/audionormalisierer/',
  ('Wird beim Audio-Normalizer etwas hochgeladen? Exportformate', ['upload','browser','lokal','datenschutz','wav','mp3','webm','export','format'],
   '''Nein. Der Audio-Normalizer arbeitet vollständig in Ihrem Browser; Ihre Dateien verlassen Ihr Gerät nicht.
- Eingabe: gängige Audioformate wie MP3, WAV, FLAC, OGG, M4A und AAC.
- Export: WAV, MP3 (320 kbps) oder WebM/Opus (128 kbps), mehrere Dateien als ZIP. WebM/Opus braucht einen Browser mit WebCodecs-Unterstützung.
- Es gibt kein festes Größenlimit; die Grenze setzt der Arbeitsspeicher Ihres Geräts.'''),
  ('Does the Audio Normalizer upload anything? Export formats', ['upload','browser','local','privacy','wav','mp3','webm','export','format'],
   '''No. The Audio Normalizer runs entirely in your browser; your files never leave your device.
- Input: common audio formats such as MP3, WAV, FLAC, OGG, M4A and AAC.
- Export: WAV, MP3 (320 kbps) or WebM/Opus (128 kbps), several files as a ZIP. WebM/Opus needs a browser with WebCodecs support.
- There is no fixed size limit; your device's memory sets the limit.'''),
  prov(N,'src/utils/audioUtils.ts:107-111','src/components/AppDropZone.vue:12','src/locales/de.json'))
)

# ---------- 19-Band EQ Pro ----------
E = 'Equalizer-19'
write('equalizer-19',
 sec('equalizer-19','bedienung','aufnehmen-exportieren','/equaliser19/app',
  ('Mit dem 19-Band EQ Pro bearbeiten und das Ergebnis speichern', ['equalizer','aufnahme','export','offline','wav','speichern','presets'],
   '''1. Öffnen Sie den 19-Band EQ Pro und laden Sie eine Audiodatei.
2. Stellen Sie die 19 Bänder (20 Hz bis 20 kHz) und bei Bedarf den Kompressor ein, oder wählen Sie ein Preset. Eigene Presets können Sie speichern.
3. Zum Speichern haben Sie zwei Wege:
   - „Offline-Export“: berechnet die bearbeitete Datei schneller als in Echtzeit als WAV (für Titel bis 20 Minuten).
   - „Aufnahme starten“: nimmt die Wiedergabe in Echtzeit auf, als WAV (16, 24 oder 32 Bit Float) oder WebM (Opus). Danach „Speichern“.
Rückgängig und Wiederholen: Strg+Z und Strg+Y.'''),
  ('Edit with the 19-Band EQ Pro and save the result', ['equalizer','recording','export','offline','wav','save','presets'],
   '''1. Open the 19-Band EQ Pro and load an audio file.
2. Adjust the 19 bands (20 Hz to 20 kHz) and, if needed, the compressor, or pick a preset. You can save your own presets.
3. There are two ways to save:
   - “Offline export”: renders the processed file faster than real time as WAV (for tracks up to 20 minutes).
   - “Start recording”: records the playback in real time as WAV (16, 24 or 32-bit float) or WebM (Opus). Then “Save”.
Undo and redo: Ctrl+Z and Ctrl+Y.'''),
  prov(E,'src/i18n/de.ts','src/i18n/en.ts','src/utils/offlineRender.ts:13'),
  facts=['equalizer-19.offline_max_min'])
 + sec('equalizer-19','technik','verarbeitung','/equaliser19/',
  ('Arbeitet der 19-Band EQ Pro im Browser?', ['browser','upload','lokal','mikrofon','line-in','datenschutz','limit'],
   '''Ja. Der 19-Band EQ Pro läuft vollständig in Ihrem Browser, ohne Upload.
- Neben Dateien können Sie auch einen Audio-Eingang nutzen, etwa Mikrofon oder Line-In; dafür fragt der Browser nach Ihrer Erlaubnis.
- Der „Offline-Export“ ist auf 20 Minuten Spieldauer begrenzt. Für längere Titel verwenden Sie „Aufnahme starten“.
- Meldung „Die Datei konnte nicht gelesen werden.“: Ihr Browser kann das Format nicht dekodieren; wandeln Sie die Datei vorher zum Beispiel mit dem Audio-Konverter in WAV oder MP3 um.'''),
  ('Does the 19-Band EQ Pro run in the browser?', ['browser','upload','local','microphone','line-in','privacy','limit'],
   '''Yes. The 19-Band EQ Pro runs entirely in your browser, without an upload.
- Besides files you can use an audio input such as a microphone or line-in; your browser asks for permission first.
- “Offline export” is limited to 20 minutes of playing time. For longer tracks, use “Start recording”.
- “The file could not be read.”: your browser cannot decode the format; convert it to WAV or MP3 first, for example with the Audio Converter.'''),
  prov(E,'README.md','src/utils/offlineRender.ts:13','src/i18n/de.ts'),
  facts=['equalizer-19.offline_max_min'])
)

# ---------- Interaktiver Audio-Equalizer ----------
I = 'Interaktiver-Audioequalizer'
write('interaktiver-audioequalizer',
 sec('interaktiver-audioequalizer','bedienung','anhoeren','/audioequalizer/app',
  ('Musik mit dem Interaktiven Audio-Equalizer anhören', ['equalizer','presets','anhören','visualisierung','15 band'],
   '''1. Öffnen Sie den Interaktiven Audio-Equalizer und klicken Sie auf „Audiodateien wählen“.
2. Stellen Sie die 15 Bänder (32 Hz bis 16 kHz) ein oder wählen Sie über „Preset wählen …“ eine Vorlage wie Rock, Pop, Jazz, Klassik oder Stimme. Eigene Presets können Sie speichern; „Zurücksetzen“ stellt alle Bänder auf neutral.
3. Die Visualisierung zeigt das Frequenzspektrum live.
Wichtig: Dieses Tool ist zum Anhören gedacht und speichert keine bearbeitete Datei. Zum Speichern nutzen Sie den 19-Band EQ Pro.'''),
  ('Listen to music with the Interactive Audio Equalizer', ['equalizer','presets','listen','visualization','15 band'],
   '''1. Open the Interactive Audio Equalizer and click “Choose Audio Files”.
2. Adjust the 15 bands (32 Hz to 16 kHz) or pick a template via “Choose preset …” such as Rock, Pop, Jazz, Classical or Vocal. You can save your own presets; “Reset” sets all bands back to neutral.
3. The visualization shows the frequency spectrum live.
Important: this tool is for listening and does not save a processed file. To save, use the 19-Band EQ Pro.'''),
  prov(I,'src/stores/i18n.js:15-42','src/composables/useAudioEqualizer.js:15-31','src/stores/presets.js'))
 + sec('interaktiver-audioequalizer','technik','verarbeitung','/audioequalizer/',
  ('Interaktiver Audio-Equalizer: Upload, Export und Unterschied zum 19-Band EQ Pro', ['upload','browser','export','speichern','unterschied','19 band'],
   '''Der Interaktive Audio-Equalizer läuft vollständig in Ihrem Browser; es wird nichts hochgeladen.
Er bietet 15 Bänder, mehrere Visualisierungen und eine Wiedergabeliste mit Zufallswiedergabe und Wiederholen, aber keinen Export.
Der 19-Band EQ Pro hat 19 Bänder, einen Kompressor, einen Audio-Eingang (zum Beispiel Mikrofon) und kann das Ergebnis als WAV oder WebM speichern.'''),
  ('Interactive Audio Equalizer: upload, export and difference to the 19-Band EQ Pro', ['upload','browser','export','save','difference','19 band'],
   '''The Interactive Audio Equalizer runs entirely in your browser; nothing is uploaded.
It offers 15 bands, several visualizations and a playlist with shuffle and loop, but no export.
The 19-Band EQ Pro has 19 bands, a compressor, an audio input (for example a microphone) and can save the result as WAV or WebM.'''),
  prov(I,'src/components/AudioPlayer.vue:98','src/composables/useAudioEqualizer.js:15-31'))
)
