from _lib import sec, write, prov

# ---------- Wiedergabelisten-Generator ----------
G = 'Playlist-Generator'
write('playlist-generator',
 sec('playlist-generator','bedienung','erstellen','/playlist_generator/app',
  ('Eine Wiedergabeliste (zum Beispiel M3U) erstellen', ['wiedergabeliste','playlist','m3u','erstellen','speichern','sortieren'],
   '''1. Öffnen Sie den Wiedergabelisten-Generator und klicken Sie auf „Dateien hinzufügen“ oder „Ordner hinzufügen“ (auch ZIP-Archive und vorhandene Listen im Format M3U, M3U8, PLS oder XSPF sind möglich).
2. Sortieren Sie die Titel alphabetisch, nach Datum, Interpret, zufällig oder von Hand.
3. Wählen Sie das Ausgabeformat, zum Beispiel M3U.
4. Klicken Sie auf „Speichern“ oder kopieren Sie die Liste mit „Kopieren“.
Wichtig für M3U und XSPF: Speichern Sie die Wiedergabeliste im selben Ordner wie Ihre Audiodateien, damit Mediaplayer wie VLC die Titel finden.'''),
  ('Create a playlist (for example M3U)', ['playlist','m3u','create','save','sort'],
   '''1. Open the Audio Playlist Generator and click “Add Files” or “Add Folder” (ZIP archives and existing M3U, M3U8, PLS or XSPF lists also work).
2. Sort the tracks alphabetically, by date, by artist, randomly or by hand.
3. Choose the output format, for example M3U.
4. Click “Save As...” or copy the list with “Copy”.
Important for M3U and XSPF: save the playlist in the same folder as your audio files so that media players such as VLC can find the tracks.'''),
  prov(G,'src/i18n/de.ts:119-160','src/i18n/en.ts','src/components/PlaylistConfig.vue:48,58','src/stores/playlist.ts:23-35,100'))
 + sec('playlist-generator','technik','formate','/playlist_generator/',
  ('Wiedergabelisten-Generator: Formate und Datenschutz', ['formate','m3u','m3u8','pls','xspf','csv','json','upload','browser'],
   '''Der Wiedergabelisten-Generator läuft vollständig in Ihrem Browser und lädt nichts hoch. Er erzeugt nur die Listendatei; Ihre Audiodateien werden nicht verändert oder umgewandelt.
Ausgabeformate: M3U (Standard), M3U8, PLS, TXT, CUE, CSV, JSON, XSPF, YouTube-Kapitel (TXT), Markdown und BBCode.
Möchten Sie mehrere Titel zu einer einzigen Audiodatei zusammenfügen, nutzen Sie den Wiedergabelisten-Konverter.'''),
  ('Audio Playlist Generator: formats and privacy', ['formats','m3u','m3u8','pls','xspf','csv','json','upload','browser'],
   '''The Audio Playlist Generator runs entirely in your browser and uploads nothing. It only creates the list file; your audio files are not changed or converted.
Output formats: M3U (default), M3U8, PLS, TXT, CUE, CSV, JSON, XSPF, YouTube chapters (TXT), Markdown and BBCode.
To join several tracks into a single audio file, use the Playlist to WebM Converter.'''),
  prov(G,'src/stores/playlist.ts:23-35,437-447'))
)

# ---------- Wiedergabelisten-Konverter ----------
P = 'Playliste-Konverter'
write('playliste-konverter',
 sec('playliste-konverter','bedienung','zusammenfuegen','/playlistkonverter/app.html',
  ('Mehrere Audiodateien zu einer Datei zusammenfügen', ['zusammenfügen','tracks','eine datei','crossfade','mp3','webm','konvertieren'],
   '''1. Öffnen Sie den Wiedergabelisten-Konverter und klicken Sie auf „Dateien auswählen“ oder „Ordner auswählen“.
2. Bringen Sie die Tracks in die gewünschte Reihenfolge.
3. Wählen Sie unter „Übergänge und Bearbeitung“, was „Zwischen den Tracks“ passieren soll: „Direkt“, „Pause“ oder „Crossfade“. Optional: „Lautstärke der Tracks angleichen“ (−16 LUFS) und „Stille am Anfang und Ende entfernen“.
4. Wählen Sie das Ausgabeformat: MP3 (Standard), WebM (Opus) oder OGG (Vorbis), mit 64 bis 320 kbps.
5. Klicken Sie auf „Track(s) konvertieren“ und danach auf „„{Name}“ herunterladen“.'''),
  ('Join several audio files into one file', ['join','merge','tracks','one file','crossfade','mp3','webm','convert'],
   '''1. Open the Playlist to WebM Converter and click “Select files” or “Select folder”.
2. Put the tracks in the order you want.
3. Under “Transitions and editing”, choose what happens “Between tracks”: “Direct”, “Pause” or “Crossfade”. Optional: “Even out track loudness” (−16 LUFS) and “Remove silence at start and end”.
4. Choose the output format: MP3 (default), WebM (Opus) or OGG (Vorbis), at 64 to 320 kbps.
5. Click “Convert track(s)” and then the download button for your file.'''),
  prov(P,'src/i18n/locales/de.json:42-56,153,204','src/i18n/locales/en.json:42-56,204','src/stores/converter.ts:73-74'))
 + sec('playliste-konverter','technik','verarbeitung','/playlistkonverter/',
  ('Wiedergabelisten-Konverter: Upload, Grenzen und Löschung', ['upload','server','größe','limit','500 mb','5 gb','anzahl','tracks','gelöscht'],
   '''Der Wiedergabelisten-Konverter fügt die Tracks auf dem KodiniTools-Server zusammen; Ihre Dateien werden dafür hochgeladen.
Grenzen: höchstens 500 MB pro Datei und 5 GB pro Wiedergabeliste, bis zu 200 Dateien pro Upload.
Ihre Dateien werden nach 1 Stunde ohne Aktivität automatisch vom Server gelöscht.'''),
  ('Playlist to WebM Converter: upload, limits and deletion', ['upload','server','size','limit','500 mb','5 gb','number','tracks','deleted'],
   '''The Playlist to WebM Converter joins the tracks on the KodiniTools server, so your files are uploaded.
Limits: up to 500 MB per file and 5 GB per playlist, up to 200 files per upload.
Your files are deleted from the server automatically after 1 hour without activity.'''),
  prov(P,'server/config.js:18-24','server/app.js:115-514','index.html:227,348'),
  facts=['playliste-konverter.max_file_mb','playliste-konverter.max_total_gb','playliste-konverter.max_files','playliste-konverter.session_ttl_min'])
)

# ---------- Videokonverter ----------
V = 'Videokonverter'
write('videokonverter',
 sec('videokonverter','bedienung','umwandeln','/videokonverter/app/',
  ('Ein Video in ein anderes Format umwandeln', ['video','umwandeln','mp4','webm','mov','konvertieren','herunterladen','qualität'],
   '''1. Öffnen Sie den Videokonverter und ziehen Sie Ihr Video in das Upload-Feld oder klicken Sie darauf, um eine Datei auszuwählen.
2. Wählen Sie bei „Format:“ das Zielformat (MP4, WebM, AVI, MOV, MKV oder TS) und bei „Qualität:“ eine Stufe von Niedrig bis Ultra. Voreingestellt sind MP4 und Hoch.
3. Klicken Sie auf „Konvertieren“ und warten Sie, bis die Umwandlung fertig ist.
4. Klicken Sie auf „Herunterladen“.'''),
  ('Convert a video to another format', ['video','convert','mp4','webm','mov','download','quality'],
   '''1. Open the Video Converter and drop your video onto the upload area or click it to choose a file.
2. Choose the target format under “Format:” (MP4, WebM, AVI, MOV, MKV or TS) and a level from low to Ultra under “Quality:”. MP4 and high are preset.
3. Click “Convert” and wait until the conversion is done.
4. Click “Download”.'''),
  prov(V,'frontend/js/i18n.js:43-52,107-116','frontend/js/converter.js:172-173,525-532'))
 + sec('videokonverter','technik','verarbeitung','/videokonverter/',
  ('Videokonverter: Upload, Größenlimit und Löschung', ['upload','server','größe','limit','5 gb','gelöscht','formate','flv','wmv'],
   '''Der Videokonverter wandelt auf dem KodiniTools-Server um; Ihr Video wird dafür hochgeladen.
- Eingabe: MP4, WebM, AVI, MOV, MKV, FLV, WMV und TS. FLV und WMV sind nur als Quelle möglich, nicht als Ziel.
- Höchstgröße: 5 GB pro Datei.
- Löschung: Die Quelldatei wird nach der Umwandlung gelöscht, das Ergebnis nach Ihrem Download. Laden Sie es nicht herunter, wird es nach 15 Minuten automatisch entfernt.
- Es sind höchstens 10 Uploads innerhalb von 15 Minuten möglich.'''),
  ('Video Converter: upload, size limit and deletion', ['upload','server','size','limit','5 gb','deleted','formats','flv','wmv'],
   '''The Video Converter converts on the KodiniTools server, so your video is uploaded.
- Input: MP4, WebM, AVI, MOV, MKV, FLV, WMV and TS. FLV and WMV are only possible as a source, not as a target.
- Maximum size: 5 GB per file.
- Deletion: the source file is deleted after conversion and the result after your download. If you do not download it, it is removed automatically after 15 minutes.
- At most 10 uploads are possible within 15 minutes.'''),
  prov(V,'backend/src/config.ts:11-30','backend/src/routes/convert.ts:203-219','frontend/js/converter.js:525-532'),
  facts=['videokonverter.max_gb','videokonverter.cleanup_min'])
)

# ---------- Audio-Visualizer ----------
Vi = 'Visualizer'
write('visualizer',
 sec('visualizer','bedienung','video-erstellen','/visualizer/app',
  ('Aus Musik ein Video mit Visualisierung erstellen', ['musikvideo','visualisierung','video','tiktok','reel','youtube','mp4','gif','webm'],
   '''1. Öffnen Sie den Audio-Visualizer und laden Sie eine Audiodatei; optional ein Bild oder Video als Hintergrund. Auch das Mikrofon ist als Quelle möglich.
2. Wählen Sie eine Visualisierung und das Format, etwa TikTok/Reel/Story (1080×1920), Post (1080×1080) oder YouTube (1920×1080).
3. Speichern Sie das Ergebnis auf einem dieser Wege:
   - Aufnahme in Echtzeit, danach „Video herunterladen“ (WebM).
   - „MP4 speichern“ für eine MP4-Datei.
   - „Offline exportieren“ erstellt MP4 schneller als in Echtzeit (nur in Chrome und Edge).
   - „Als GIF exportieren“ für ein animiertes GIF.'''),
  ('Create a video with visualization from music', ['music video','visualization','video','tiktok','reel','youtube','mp4','gif','webm'],
   '''1. Open the Audio Visualizer and load an audio file; optionally an image or video as background. The microphone also works as a source.
2. Pick a visualization and a format, such as TikTok/Reel/Story (1080×1920), Post (1080×1080) or YouTube (1920×1080).
3. Save the result in one of these ways:
   - Record in real time, then “Download Video” (WebM).
   - “Save MP4” for an MP4 file.
   - “Export offline” creates MP4 faster than real time (Chrome and Edge only).
   - “Export as GIF” for an animated GIF.'''),
  prov(Vi,'src/lib/i18n/de.ts','src/lib/i18n/en.ts','src/components/FileUploadPanel.vue:67','README.md'))
 + sec('visualizer','technik','verarbeitung','/visualizer/',
  ('Audio-Visualizer: Was läuft im Browser, was auf dem Server?', ['upload','server','browser','mp4','gif','gelöscht','größe','limit'],
   '''Der Audio-Visualizer arbeitet gemischt:
- Im Browser: die Visualisierung, die Echtzeit-Aufnahme als WebM und der „Offline exportieren“-Export als MP4 (Chrome und Edge).
- Auf dem KodiniTools-Server: „MP4 speichern“ (Umwandlung der Aufnahme), „Als GIF exportieren“ und der Export in hoher Qualität. Dafür wird die Datei hochgeladen, höchstens 5 GB.
Dateien auf dem Server werden nach 1 Stunde automatisch gelöscht.'''),
  ('Audio Visualizer: what runs in the browser, what on the server?', ['upload','server','browser','mp4','gif','deleted','size','limit'],
   '''The Audio Visualizer works in two ways:
- In the browser: the visualization, real-time recording as WebM and “Export offline” as MP4 (Chrome and Edge).
- On the KodiniTools server: “Save MP4” (converting the recording), “Export as GIF” and the high-quality export. For these the file is uploaded, up to 5 GB.
Files on the server are deleted automatically after 1 hour.'''),
  prov(Vi,'server/routes/api.js:58,114,201,707,1042','src/lib/i18n/de.ts:1264-1290'),
  facts=['visualizer.upload_max_gb','visualizer.cleanup_min'])
)

# ---------- Alarmtool ----------
Al = 'Alarmtool'
write('alarmtool',
 sec('alarmtool','bedienung','aufnehmen','/alarmtool/app/',
  ('Einen Alarmton erstellen und als Datei speichern', ['alarm','alarmton','aufnahme','mp3','wav','download','preset'],
   '''1. Öffnen Sie das Alarmtool und wählen Sie ein Alarm-Preset; mit „Abspielen“ hören Sie es an. Klang, Wellenform und Filter können Sie anpassen.
2. Starten Sie den Alarm, wählen Sie unter „Dauer:“ 30 Sekunden bis 5 Minuten und bei Bedarf unter „Umwandeln in:“ MP3 oder WAV.
3. Klicken Sie auf „Aufnahme starten“. Nach der gewählten Dauer erscheint „Download“.
Tastenkürzel: Leertaste startet und pausiert, Esc stoppt, M schaltet stumm, L wiederholt.'''),
  ('Create an alarm sound and save it as a file', ['alarm','alarm sound','recording','mp3','wav','download','preset'],
   '''1. Open the Alarm Tool and pick an alarm preset; “Play” lets you listen to it. You can adjust sound, waveform and filter.
2. Start the alarm, choose a duration from 30 seconds to 5 minutes and, if you like, MP3 or WAV under “Convert to:”.
3. Click “Start Recording”. After the chosen duration, “Download” appears.
Shortcuts: Space starts and pauses, Esc stops, M mutes, L loops.'''),
  prov(Al,'src/i18n/de.ts:145-171','src/i18n/en.ts'))
 + sec('alarmtool','technik','verarbeitung','/alarmtool/',
  ('Alarmtool: Upload und gespeicherte Einstellungen', ['upload','browser','einstellungen','speichern','json','datenschutz'],
   '''Das Alarmtool erzeugt alle Töne in Ihrem Browser; es wird nichts hochgeladen.
Ihre Einstellungen können Sie im Browser speichern und laden oder als JSON-Datei exportieren und wieder importieren, etwa für ein anderes Gerät. Gespeicherte Einstellungen gehen verloren, wenn Sie die Browserdaten löschen.'''),
  ('Alarm Tool: upload and saved settings', ['upload','browser','settings','save','json','privacy'],
   '''The Alarm Tool generates all sounds in your browser; nothing is uploaded.
You can save and load your settings in the browser or export them as a JSON file and import them again, for example on another device. Saved settings are lost if you clear your browser data.'''),
  prov(Al,'src/components/SettingsPanel.vue:28','CONTEXT.md'))
)

# ---------- Musikplayer ----------
U = 'Ultimativer-Musikplayer'
write('ultimativer-musikplayer',
 sec('ultimativer-musikplayer','bedienung','abspielen','/ultimativer-musikplayer/app/',
  ('Eigene Musik im Musikplayer abspielen', ['abspielen','musik','ordner','playlist','equalizer','visualizer'],
   '''1. Öffnen Sie den Musikplayer und klicken Sie auf „Dateien auswählen“ oder „Ordner auswählen“, oder legen Sie Dateien und Ordner im Feld ab.
2. Die Titel erscheinen in der Wiedergabeliste; dort können Sie suchen, mischen und wiederholen.
3. Mit dem Equalizer passen Sie den Klang an, die Visualisierung bietet 10 Modi.'''),
  ('Play your own music in the Music Player', ['play','music','folder','playlist','equalizer','visualizer'],
   '''1. Open the Music Player and click “Select Files” or “Select Folder”, or drop files and folders onto the area.
2. The tracks appear in the playlist, where you can search, shuffle and repeat.
3. The equalizer adjusts the sound; the visualization offers 10 modes.'''),
  prov(U,'src/components/vue/ultimativer-musikplayer/i18n/locales/de.js:14,48-50','src/components/vue/ultimativer-musikplayer/i18n/locales/en.js'))
 + sec('ultimativer-musikplayer','technik','verarbeitung','/ultimativer-musikplayer/',
  ('Musikplayer: Werden meine Dateien hochgeladen?', ['upload','browser','lokal','datenschutz','export'],
   '''Nein. Ihre Audiodateien bleiben lokal; der Musikplayer spielt sie direkt in Ihrem Browser ab. Er ist ein reiner Player und speichert keine bearbeiteten Dateien.'''),
  ('Music Player: are my files uploaded?', ['upload','browser','local','privacy','export'],
   '''No. Your audio files stay local; the Music Player plays them right in your browser. It is a player only and does not save processed files.'''),
  prov(U,'src/components/vue/ultimativer-musikplayer/i18n/locales/de.js:34','src/components/vue/ultimativer-musikplayer/AudioUploader.vue:42'))
)

# ---------- Moderner Musikplayer (Radio) ----------
R = 'Moderner-Musikplayer'
write('moderner-musikplayer',
 sec('moderner-musikplayer','bedienung','radio','/modernermusikplayer/',
  ('KodiniTools Radio im Modernen Musikplayer hören', ['radio','hören','abspielen','einschalten','musik'],
   '''1. Öffnen Sie den Modernen Musikplayer.
2. Klicken Sie auf „Radio einschalten“. Sie steigen live an der aktuellen Stelle der Sendung ein; alle Hörer hören dasselbe. Mit „Radio ausschalten“ beenden Sie die Wiedergabe.
3. Angezeigt werden der laufende Titel mit Künstler und die Restzeit. Die Lautstärke stellen Sie mit dem Regler ein, „Stumm“ schaltet den Ton ab.
4. Ist der „Sendeplan“ eingeblendet, sehen Sie dort, was „Jetzt“ läuft, was „Als Nächstes“ kommt und die kommenden Sendungen.
Titel auswählen, vor- oder zurückspringen, spulen oder mischen können Hörer nicht; das Programm wird zentral zusammengestellt.
Das Aussehen wählen Sie oben unter „Theme“: Hell, Dunkel oder System. Die Wahl merkt sich Ihr Browser.'''),
  ('Listen to KodiniTools Radio in the Modern Music Player', ['radio','listen','play','turn on','music'],
   '''1. Open the Modern Music Player.
2. Click “Turn radio on”. You join the broadcast live at its current position; all listeners hear the same. “Turn radio off” stops playback.
3. The current track with artist and the remaining time are shown. Set the volume with the slider; “Mute” turns the sound off.
4. If the “Schedule” is shown, it lists what plays “Now”, what comes “Up next” and the upcoming shows.
Listeners cannot pick tracks, skip, seek or shuffle; the programme is put together centrally.
Choose the look at the top under “Theme”: Light, Dark or System. Your browser remembers the choice.'''),
  prov(R,'src/locales/de.json','src/locales/en.json','src/stores/player.ts:36,118-150,380-386','src/components/player/PlayerControls.vue','src/components/ScheduleBoard.vue','src/components/PlayerNavigation.vue:15-22'))
 + sec('moderner-musikplayer','technik','eigene-dateien','/modernermusikplayer/',
  ('Kann ich im Modernen Musikplayer eigene Dateien abspielen?', ['eigene dateien','hochladen','upload','server','radio'],
   '''Nein. Der Moderne Musikplayer spielt das KodiniTools Radio, das vom KodiniTools-Server gestreamt wird. Eigene Dateien können Besucher dort nicht hochladen.
Für Ihre eigene Musik nutzen Sie den Musikplayer; er spielt Ihre Dateien lokal im Browser ab.'''),
  ('Can I play my own files in the Modern Music Player?', ['own files','upload','server','radio'],
   '''No. The Modern Music Player plays KodiniTools Radio, streamed from the KodiniTools server. Visitors cannot upload their own files there.
For your own music, use the Music Player; it plays your files locally in the browser.'''),
  prov(R,'src/locales/de.json','src/components/admin'))
)
