# -*- coding: utf-8 -*-
"""Abschnitte zum Video-Cutter (Repo Video-Cutter), DE/EN – Entwürfe bis zur Veröffentlichung.
Stand: Video-Cutter main 0de47a6 (nach PR #200); Zeilenangaben älterer Abschnitte beziehen sich auf e483bab346 (beschreibt das aktuelle Verhalten; Befunde siehe befunde.md).

Aufruf (im Chatbot-Repo): python3 -I vc.py kb/sections/video-cutter.json
Schreibt bzw. ersetzt nur die hier definierten IDs (Status entwurf).
"""
import json, os, sys

TOOL = 'video-cutter'
REPO = 'Video-Cutter'
C = 'e483bab346'
C2 = '0de47a6'  # main nach PR #200 (eigener Bereich je Browser)
HOME = 'https://kodinitools.com/video-cutter/'
CLASSIC = 'https://kodinitools.com/video-cutter/classic'
I18N = 'src/i18n.ts'
PAGE = 'src/pages/TimelineEditorPage.vue'
TV = 'src/components/timeline/TimelineView.vue'
MP = 'src/components/timeline/MediaPool.vue'
CI = 'src/components/timeline/ClipInspector.vue'
TI = 'src/components/timeline/TextInspector.vue'
GI = 'src/components/timeline/GraphicInspector.vue'
PP = 'src/components/timeline/PreviewPlayer.vue'
EX = 'src/components/timeline/ExportDialog.vue'
PD = 'src/components/timeline/ProjectDialog.vue'
AI = 'src/components/timeline/AiInspector.vue'
OPS = 'src/timeline/model/ops.ts'
CFG = 'server/src/config.ts'
MEDIA = 'server/src/routes/media.ts'
AIR = 'server/src/routes/ai.ts'
README = 'README.md'
VT = 'src/components/VideoTrimmer.vue'


def prov(paths):
    out = []
    for p in paths:
        p = p if isinstance(p, tuple) else (p, None)
        e = {'repo': REPO, 'commit': p[2] if len(p) > 2 else C, 'path': p[0]}
        if p[1]:
            e['lines'] = p[1]
        out.append(e)
    if I18N not in [o['path'] for o in out]:
        out.append({'repo': REPO, 'commit': C, 'path': I18N})
    return out


T = []


def add(slug, topic, url, paths, de, en):
    T.append((slug, topic, url, paths, de, en))


def tx(s):
    return '\n'.join(line.strip() for line in s.strip().split('\n'))


# ================================================================ Überblick / FAQ
add('ueberblick', 'ueberblick', HOME,
    [(PAGE, '60-112'), ('src/router/index.ts', '10-27'), ('index.html', '6-14'), (README, '1-12')],
    ('Was kann der Video-Cutter?',
     ['überblick', 'was kann', 'funktionen', 'aufbau', 'aufgebaut', 'seite', 'video-cutter', 'video cutter', 'videoeditor', 'video-editor', 'videoschnitt', 'video kürzen', 'video bearbeiten', 'timeline', 'zeitleiste'],
     tx('''Der Video-Cutter ist ein Video-Editor mit Mehrspur-Timeline im Browser. Sie laden Videos, Tondateien und Bilder hoch, legen sie auf die Timeline, kürzen, teilen und verschieben Clips, fügen Texte, Formen, Musik, Übergänge und Effekte hinzu und exportieren das Ergebnis als MP4-Datei. Dazu kommen KI-Funktionen wie Untertitel, Schnittvorschläge und Sprecherstimmen.
     Aufbau des Editors („Video-Editor“): Oben stehen „Projekt“ (speichern und öffnen), Format, „Bilder/s“ und „Hintergrund“, der Link „Zum bisherigen Editor“ und „Exportieren“. Links ist die Seitenleiste mit „Medien“, „Ton-Ordner (MP3)“, „Geteilte Videos“ und den Feldern zum markierten Clip („Clip“, „Text bearbeiten“, „Zeitlich verschieben“), dazu „Takt der Musik“ und „KI-Assistent“. Rechts liegen die Vorschau und darunter die Timeline.
     Ablauf in Kürze: Datei hochladen, mit „+ Timeline“ auf die Timeline legen, bearbeiten, „Exportieren“ und herunterladen.
     Wichtig: Die Bearbeitung läuft auf dem Server von KodiniTools. Die Dateien werden dafür hochgeladen.''')),
    ('What can the Video Cutter do?',
     ['overview', 'what can it do', 'features', 'layout', 'laid out', 'structure', 'page', 'video cutter', 'video editor', 'video editing', 'cut video', 'trim video', 'edit video', 'timeline'],
     tx('''The Video Cutter is a video editor with a multi-track timeline in the browser. You upload videos, audio files and images, put them on the timeline, trim, split and move clips, add texts, shapes, music, transitions and effects, and export the result as an MP4 file. On top come AI features such as subtitles, cut suggestions and voice-overs.
     Editor layout (“Video editor”): at the top are “Project” (save and open), format, “Frames/s” and “Background”, the link “Open the classic editor” and “Export”. On the left is the sidebar with “Media”, “Audio folder”, “Shared videos” and the panels for the selected clip (“Clip”, “Edit text”, “Move in time”), plus “Music beat” and “AI assistant”. On the right are the preview and the timeline below it.
     Workflow in short: upload a file, put it on the timeline with “+ Timeline”, edit, “Export” and download.
     Important: editing runs on the KodiniTools server. Your files are uploaded for this.''')))

add('kosten', 'faq', HOME, [('index.html', '6-10'), ('src/stores/settings.ts', '8-19')],
    ('Kostet der Video-Cutter etwas? Brauche ich ein Konto?',
     ['kosten', 'kostenlos', 'gratis', 'preis', 'anmeldung', 'registrierung', 'konto', 'login', 'wasserzeichen'],
     tx('''Nein. Der Video-Cutter ist kostenlos und ohne Anmeldung oder Konto nutzbar. Im Werkzeug gibt es keine Bezahlfunktion und kein Wasserzeichen im exportierten Video.
     Grenzen setzt der Server: zum Beispiel die Dateigröße beim Hochladen, die Länge der Timeline und die Zahl der Aufträge, die gleichzeitig laufen können. Details finden Sie unter „Grenzen“.''')),
    ('Does the Video Cutter cost anything? Do I need an account?',
     ['cost', 'free', 'price', 'pricing', 'sign up', 'sign-up', 'registration', 'account', 'login', 'watermark'],
     tx('''No. The Video Cutter is free and can be used without signing up or an account. The tool has no payment feature and adds no watermark to the exported video.
     Limits come from the server: for example the file size for uploads, the length of the timeline and how many jobs can run at the same time. See “Limits” for details.''')))

add('zwei-editoren', 'faq', HOME,
    [('src/router/index.ts', '10-27'), (PAGE, '79-80'), ('src/App.vue', '34-55'), (README, '216-224')],
    ('Neuer Editor und bisheriger Editor: Was ist der Unterschied?',
     ['bisheriger editor', 'klassischer editor', 'alter editor', 'neuer editor', 'classic', 'zum bisherigen editor', 'zum neuen editor', 'unterschied', 'zwei editoren', 'meine videos'],
     tx('''Der Video-Cutter hat zwei Editoren:
     - Der Editor mit Timeline („Video-Editor“) ist der Standard. Er öffnet sich unter kodinitools.com/video-cutter/ und bietet Mehrspur-Timeline, Vorschau, Texte, Grafiken, Musik, Übergänge, KI-Funktionen und Export.
     - Der bisherige Editor ist über den Link „Zum bisherigen Editor“ oben im Editor erreichbar. Er arbeitet mit einer Liste „Meine Videos“: ein Video markieren, Start und Ende setzen und „Schneiden“, oder mehrere Videos mit „Zusammenfügen“ verbinden. Zurück geht es mit „Zum neuen Editor“.
     Projekte des bisherigen Editors lassen sich im neuen Editor öffnen; sie werden dabei umgewandelt, das gespeicherte Projekt bleibt unverändert. Für neue Arbeiten empfiehlt sich der Editor mit Timeline.''')),
    ('New editor and classic editor: what is the difference?',
     ['classic editor', 'old editor', 'previous editor', 'new editor', 'classic', 'open the classic editor', 'open the new editor', 'difference', 'two editors', 'my videos'],
     tx('''The Video Cutter has two editors:
     - The editor with timeline (“Video editor”) is the default. It opens at kodinitools.com/video-cutter/?lang=en and offers a multi-track timeline, preview, texts, graphics, music, transitions, AI features and export.
     - The classic editor is reached with the link “Open the classic editor” at the top of the editor. It works with a list “My videos”: select a video, set start and end and “Cut”, or join several videos with “Join”. “Open the new editor” takes you back.
     Projects from the classic editor can be opened in the new editor; they are converted, and the saved project stays unchanged. For new work the timeline editor is recommended.''')))

add('welches-werkzeug', 'faq', HOME, [(README, '1-12')],
    ('Video-Cutter oder Videokonverter: Welches Werkzeug nehme ich?',
     ['videokonverter', 'welches werkzeug', 'welches tool', 'format ändern', 'umwandeln', 'video nur umwandeln', 'brauche ich den video-cutter', 'konvertieren', 'unterschied', 'nur format'],
     tx('''Wenn Sie ein Video nur in ein anderes Format umwandeln wollen (zum Beispiel MOV in MP4), ist der Videokonverter das passende Werkzeug.
     Den Video-Cutter nehmen Sie, wenn Sie das Video bearbeiten wollen: kürzen, Teile herausschneiden, mehrere Clips aneinanderreihen, Texte, Musik oder Übergänge hinzufügen, das Seitenverhältnis ändern (etwa 9:16 für Reels) oder Untertitel erzeugen. Der Export des Video-Cutters ist immer eine MP4-Datei (H.264 mit AAC-Ton); nur der verlustfreie Export behält das Originalformat.''')),
    ('Video Cutter or Video Converter: which tool should I use?',
     ['video converter', 'which tool', 'change format', 'convert', 'conversion', 'difference', 'only format'],
     tx('''If you only want to convert a video to another format (for example MOV to MP4), the Video Converter is the right tool.
     Use the Video Cutter when you want to edit the video: trim it, cut parts out, line up several clips, add texts, music or transitions, change the aspect ratio (such as 9:16 for Reels) or create subtitles. The Video Cutter always exports an MP4 file (H.264 with AAC audio); only the lossless export keeps the original format.''')))

# ================================================================ Medien
add('medien-hochladen', 'bedienung', HOME,
    [(MP, '280-330'), (MEDIA, '20-45'), (CFG, '36-40'), ('src/stores/mediaPool.ts', None)],
    ('Wie lade ich Videos, Ton oder Bilder in den Video-Cutter?',
     ['hochladen', 'upload', 'laden', 'datei öffnen', 'importieren', 'medien', 'medienliste', 'ziehen', 'drag and drop', 'mehrere dateien', 'videos hochladen'],
     tx('''Videos, Tondateien und Bilder laden Sie in der Seitenleiste im Bereich „Medien“:
     1. Auf „+ Videos, Ton oder Bilder hochladen“ klicken und eine oder mehrere Dateien wählen, oder die Dateien in den Bereich ziehen.
     2. Jede Datei wird auf den Server hochgeladen („Lädt hoch … %“). Danach bereitet der Server für Videos eine Vorschau-Kopie, eine Wellenform und einen Filmstreifen vor („Vorschau wird vorbereitet …“), bis „Bereit“ erscheint.
     3. Mit „+ Timeline“ legen Sie die Datei am Abspielkopf auf die Timeline.
     Fährt man mit der Maus über ein Video, läuft eine stumme Vorschau; ein Klick spielt es mit Ton. Tondateien hört man per Klick an, Bilder zeigt ein Klick groß an. „Entfernen“ löscht eine Datei aus der Liste und vom Server; solange ein Clip sie verwendet, geht das nicht.
     Dateien, die weder Video noch Ton noch Bild (JPEG, PNG, WebP) sind, werden übersprungen.''')),
    ('How do I load videos, audio or images into the Video Cutter?',
     ['upload', 'load', 'open file', 'import', 'media', 'media list', 'drag', 'drag and drop', 'several files', 'upload videos'],
     tx('''You load videos, audio files and images in the sidebar under “Media”:
     1. Click “+ Upload videos, audio or images” and choose one or more files, or drag the files onto the area.
     2. Each file is uploaded to the server (“Uploading … %”). For videos the server then prepares a preview copy, a waveform and a filmstrip (“Preparing preview …”) until “Ready” appears.
     3. “+ Timeline” puts the file on the timeline at the playhead.
     Hovering over a video plays a silent preview; a click plays it with sound. A click plays an audio file, and enlarges an image. “Remove” deletes a file from the list and from the server; this is not possible while a clip uses it.
     Files that are neither video nor audio nor image (JPEG, PNG, WebP) are skipped.''')))

add('eingabeformate', 'technik', HOME,
    [(MEDIA, '20-45'), (MEDIA, '108-140'), ('src/lib/imageAssets.ts', '15-25'), (README, '330-345')],
    ('Welche Dateien kann ich im Video-Cutter verwenden?',
     ['format', 'formate', 'dateiformat', 'unterstützt', 'mp4', 'mov', 'webm', 'mkv', 'mp3', 'wav', 'm4a', 'flac', 'ogg', 'jpg', 'jpeg', 'png', 'webp', 'eingabeformat', 'welche dateien'],
     tx('''Der Video-Cutter nimmt drei Arten von Dateien an:
     - Videos: alle Dateien, die der Browser als Video meldet, etwa MP4, MOV, WebM oder MKV. Der Server prüft die Datei; ohne lesbare Dauer wird sie abgelehnt.
     - Ton: Tondateien wie MP3, M4A, WAV, OGG oder FLAC. Sie landen auf einer Ton-Spur. Ein Titelbild in der Datei zählt nicht als Bild.
     - Bilder: JPEG, PNG und WebP, höchstens 30 MB und höchstens 12.000 Pixel Kantenlänge. Durchsichtige Bereiche von PNG und WebP bleiben erhalten.
     Ob ein seltenes Video- oder Tonformat funktioniert, hängt davon ab, ob der Server es lesen kann. Klappt es nicht, wandeln Sie die Datei vorher mit dem Videokonverter oder dem Audio-Konverter um (Video in MP4, Ton mit dem Audio-Konverter).''')),
    ('Which files can I use in the Video Cutter?',
     ['format', 'formats', 'file format', 'supported', 'mp4', 'mov', 'webm', 'mkv', 'mp3', 'wav', 'm4a', 'flac', 'ogg', 'jpg', 'jpeg', 'png', 'webp', 'input format', 'which files'],
     tx('''The Video Cutter accepts three kinds of files:
     - Videos: any file the browser reports as video, such as MP4, MOV, WebM or MKV. The server checks the file; without a readable duration it is rejected.
     - Audio: audio files such as MP3, M4A, WAV, OGG or FLAC. They go on an audio track. Cover art inside the file does not count as an image.
     - Images: JPEG, PNG and WebP, at most 30 MB and at most 12,000 pixels per side. Transparent areas of PNG and WebP are kept.
     Whether a rare video or audio format works depends on whether the server can read it. If it fails, convert the file first with the Video Converter (to MP4) or the Audio Converter.''')))

# ================================================================ Timeline-Grundlagen
add('timeline-einfuegen', 'bedienung', HOME,
    [(MP, '330-420'), (README, '226-232'), (OPS, '1660-1700')],
    ('Wie lege ich ein Video auf die Timeline?',
     ['auf die timeline', 'timeline einfügen', '+ timeline', 'clip einfügen', 'video einfügen', 'anhängen', 'reihenfolge', 'einsetzen', 'ersetzen', 'clip ersetzen'],
     tx('''Klicken Sie in der Medienliste bei der Datei auf „+ Timeline“. Ein Video landet am Abspielkopf auf der Video-Spur, sein Ton verknüpft auf einer Ton-Spur darunter. Tondateien kommen auf eine Ton-Spur, Bilder auf eine Ebene über dem Video.
     Das erste Video legt das Projektformat fest (Größe und Bildrate). Weitere Videos mit anderer Größe werden eingepasst; freie Ränder zeigen die Hintergrundfarbe.
     Clip austauschen: Markieren Sie den Clip auf der Timeline, klicken Sie oben auf „⇄ Ersetzen“ und dann in der Medienliste bei der neuen Datei auf „⇄ Einsetzen“. Der neue Clip beginnt an derselben Stelle und übernimmt keine Einstellungen des alten. Ein Video ersetzt nur ein Video, eine Tondatei nur Ton, Texte, Formen und Bilder nur einander. „Esc“ bricht ab.''')),
    ('How do I put a video on the timeline?',
     ['on the timeline', 'add to timeline', '+ timeline', 'insert clip', 'insert video', 'append', 'order', 'use here', 'replace', 'replace clip'],
     tx('''In the media list, click “+ Timeline” next to the file. A video lands at the playhead on the video track, with its sound linked on an audio track below. Audio files go on an audio track, images on a layer above the video.
     The first video sets the project format (size and frame rate). Further videos of a different size are fitted in; free edges show the background colour.
     Swapping a clip: select the clip on the timeline, click “⇄ Replace” at the top and then “⇄ Use here” next to the new file in the media list. The new clip starts at the same spot and takes over no settings from the old one. A video only replaces a video, an audio file only audio, and texts, shapes and images only each other. “Esc” cancels.''')))

add('clips-bearbeiten', 'bedienung', HOME,
    [(TV, '640-760'), (README, '226-232'), ('src/stores/timeline.ts', '85-100')],
    ('Wie kürze, teile und verschiebe ich Clips auf der Timeline?',
     ['kürzen', 'trimmen', 'schneiden', 'teilen', 'split', 'verschieben', 'ziehen', 'clip länger', 'clip kürzer', 'rand ziehen', 'einrasten', 'snap', 'löschen', 'lücke schließen', 'herausschneiden'],
     tx('''Die wichtigsten Handgriffe auf der Timeline:
     - Verschieben: Clip anklicken und ziehen, auch auf eine andere Spur gleicher Art.
     - Kürzen: am linken oder rechten Rand des Clips ziehen.
     - Teilen: Abspielkopf an die Stelle setzen und „Teilen“ klicken (Taste S). So schneiden Sie ein Stück heraus: an beiden Enden teilen, das Mittelstück markieren und löschen.
     - Löschen: „Löschen“ (Taste Entf) lässt eine Lücke; „Löschen + Lücke schließen“ (Umschalt+Entf) rückt die späteren Clips nach.
     - Mehrere Clips markieren: mit Strg oder Umschalt klicken, Strg+A markiert alles.
     „Einrasten“ lässt Clips an Clip-Rändern, Markern und am Abspielkopf einrasten. Mit „Tempo dehnen“ ändert das Ziehen am Rand das Tempo statt die Länge (siehe „Tempo“).
     Zum Navigieren: Klick ins Lineal setzt den Abspielkopf, „Vergrößern“, „Verkleinern“ und „Alles zeigen“ (oder Strg+Mausrad) zoomen.''')),
    ('How do I trim, split and move clips on the timeline?',
     ['trim', 'shorten', 'cut', 'split', 'move', 'drag', 'make clip longer', 'make clip shorter', 'drag edge', 'snap', 'delete', 'close gap', 'cut out', 'ripple delete'],
     tx('''The main moves on the timeline:
     - Move: click a clip and drag it, also onto another track of the same kind.
     - Trim: drag the left or right edge of the clip.
     - Split: put the playhead at the spot and click “Split” (key S). To cut a piece out: split at both ends, select the middle piece and delete it.
     - Delete: “Delete” (Del key) leaves a gap; “Delete + close gap” (Shift+Del) moves the later clips up.
     - Select several clips: click with Ctrl or Shift, Ctrl+A selects everything.
     “Snap” makes clips snap to clip edges, markers and the playhead. With “Stretch speed”, dragging an edge changes the speed instead of the length (see “Speed”).
     To navigate: a click in the ruler sets the playhead, “Zoom in”, “Zoom out” and “Show all” (or Ctrl+mouse wheel) zoom.''')))

add('rueckgaengig', 'bedienung', HOME, [('src/stores/timeline.ts', '85-185'), (TV, '640-660')],
    ('Wie mache ich im Video-Cutter etwas rückgängig?',
     ['rückgängig', 'undo', 'wiederholen', 'redo', 'strg+z', 'ctrl+z', 'fehler korrigieren', 'zurück'],
     tx('''Mit „Rückgängig“ (↶, Strg+Z) nehmen Sie den letzten Schritt zurück, mit „Wiederholen“ (↷, Strg+Umschalt+Z oder Strg+Y) stellen Sie ihn wieder her. Die Knöpfe stehen links in der Werkzeugleiste der Timeline; die Tastenkürzel wirken, wenn die Timeline angeklickt ist.
     Gespeichert werden bis zu 200 Schritte. Ein Ziehen mit der Maus zählt als ein Schritt. Auch KI-Aktionen wie „Untertitel erzeugen“, „Texte übersetzen“ oder „Herausschneiden und Lücken schließen“ lassen sich so zurücknehmen.
     Nach dem Öffnen eines Projekts und nach dem Neuladen der Seite beginnt der Verlauf neu.''')),
    ('How do I undo something in the Video Cutter?',
     ['undo', 'redo', 'ctrl+z', 'take back', 'revert', 'mistake'],
     tx('''“Undo” (↶, Ctrl+Z) takes back the last step, “Redo” (↷, Ctrl+Shift+Z or Ctrl+Y) restores it. The buttons are on the left of the timeline toolbar; the shortcuts work when the timeline has been clicked.
     Up to 200 steps are kept. One mouse drag counts as one step. AI actions such as “Create subtitles”, “Translate texts” or “Cut out and close gaps” can be undone the same way.
     After opening a project and after reloading the page, the history starts again.''')))

add('tastenkuerzel', 'bedienung', HOME, [(TV, '635-662'), ('src/components/timeline/PositionFrame.vue', None)],
    ('Welche Tastenkürzel hat der Video-Cutter?',
     ['tastenkürzel', 'tastatur', 'shortcut', 'shortcuts', 'hotkey', 'leertaste', 'taste s', 'taste m', 'pfeiltasten', 'pos1', 'entf'],
     tx('''Wenn die Timeline angeklickt ist, gelten diese Tasten:
     - Leertaste: Abspielen / Pause
     - S: am Abspielkopf teilen
     - M: Marker am Abspielkopf setzen
     - Entf oder Rücktaste: markierte Clips löschen (Lücke bleibt); mit Umschalt: löschen und Lücke schließen
     - Strg+Z: rückgängig, Strg+Umschalt+Z oder Strg+Y: wiederholen
     - Strg+A: alles markieren
     - Pfeil links/rechts: ein Bild zurück/vor, mit Umschalt eine Sekunde
     - Pos1 / Ende: zum Anfang / zum Ende
     - Esc: Ziehen oder Ersetzen abbrechen, sonst Auswahl aufheben
     In der Vorschau verschieben die Pfeiltasten einen angeklickten Text oder eine Grafik (mit Umschalt in größeren Schritten). Auf dem Mac gilt Cmd statt Strg.''')),
    ('Which keyboard shortcuts does the Video Cutter have?',
     ['keyboard shortcuts', 'keyboard', 'shortcut', 'shortcuts', 'hotkey', 'space bar', 'key s', 'key m', 'arrow keys', 'home', 'delete key'],
     tx('''When the timeline has been clicked, these keys work:
     - Space: play / pause
     - S: split at the playhead
     - M: set a marker at the playhead
     - Del or Backspace: delete selected clips (gap stays); with Shift: delete and close the gap
     - Ctrl+Z: undo, Ctrl+Shift+Z or Ctrl+Y: redo
     - Ctrl+A: select all
     - Arrow left/right: one frame back/forward, with Shift one second
     - Home / End: to the start / to the end
     - Esc: cancel dragging or replacing, otherwise clear the selection
     In the preview, the arrow keys move a clicked text or graphic (with Shift in bigger steps). On a Mac use Cmd instead of Ctrl.''')))

add('spuren', 'bedienung', HOME, [('src/components/timeline/TrackHeader.vue', None), (TV, '760-900'), ('server/src/lib/render/doc.ts', '353-362')],
    ('Wie arbeite ich mit Spuren (Video-Spur, Ton-Spur, Ebene)?',
     ['spur', 'spuren', 'video-spur', 'ton-spur', 'ebene', 'ebenen', 'track', 'sperren', 'stummschalten', 'ausblenden', 'umbenennen', 'leere spuren', 'überlagern', 'mehrere spuren', 'spur hinzufügen', 'weitere spur', 'neue spur'],
     tx('''Die Timeline hat drei Arten von Spuren:
     - Video-Spuren: höhere Spuren liegen im Bild vorn. „+ Video-Spur“ legt oben eine neue an.
     - Ton-Spuren: werden gemischt. „+ Ton-Spur“ legt unten eine neue an.
     - Ebenen: für Texte, Formen, Emojis und Bilder; sie liegen über allen Videos. „+ Ebene“ legt eine neue an.
     Im Spurkopf links können Sie die Spur per Doppelklick umbenennen, nach oben oder unten schieben, sperren (dann lässt sie sich nicht ändern), stummschalten bzw. ausblenden, als Ziel für neue Texte und Grafiken festlegen und mit ✕ samt Clips entfernen. „Leere Spuren löschen“ räumt alle Spuren ohne Inhalt auf.
     Höchstens 16 Spuren und 500 Clips pro Projekt sind möglich.''')),
    ('How do I work with tracks (video track, audio track, layer)?',
     ['track', 'tracks', 'video track', 'audio track', 'layer', 'layers', 'lock', 'mute', 'hide', 'rename', 'empty tracks', 'overlay', 'several tracks', 'add track', 'another track', 'new track'],
     tx('''The timeline has three kinds of tracks:
     - Video tracks: higher tracks are in front in the picture. “+ Video track” adds one at the top.
     - Audio tracks: they are mixed together. “+ Audio track” adds one at the bottom.
     - Layers: for texts, shapes, emojis and images; they sit above all videos. “+ Layer” adds one.
     In the track header on the left you can rename the track with a double-click, move it up or down, lock it (then it cannot be changed), mute or hide it, set it as the target for new texts and graphics, and remove it with its clips via ✕. “Remove empty tracks” clears all tracks without content.
     At most 16 tracks and 500 clips per project are possible.''')))

add('ton-loesen', 'bedienung', HOME, [(README, '400-405'), (TV, '690-720')],
    ('Wie trenne ich Bild und Ton eines Videos?',
     ['ton lösen', 'ton trennen', 'bild und ton', 'audio trennen', 'verknüpft', 'verbinden', 'ton separat', 'tonspur verschieben', 'ton löschen'],
     tx('''Bild und Ton eines Videos sind auf der Timeline verknüpft und wandern gemeinsam. Zum Trennen markieren Sie den Clip und klicken oben auf „Ton lösen“. Danach lassen sich Bild und Ton einzeln markieren, verschieben, kürzen und löschen, zum Beispiel um nur den Ton zu entfernen oder ihn zu versetzen.
     Wieder zusammenfügen: beide Clips mit Strg- oder Umschalt-Klick markieren und „Verbinden“ klicken. Sie wandern dann wieder gemeinsam.''')),
    ('How do I separate the picture and sound of a video?',
     ['detach audio', 'separate audio', 'picture and sound', 'split audio', 'linked', 'link', 'audio separately', 'move audio track', 'delete audio'],
     tx('''Picture and sound of a video are linked on the timeline and move together. To separate them, select the clip and click “Detach audio” at the top. Afterwards you can select, move, trim and delete picture and sound separately, for example to remove only the sound or shift it.
     To link them again: select both clips with Ctrl- or Shift-click and click “Link”. They then move together again.''')))

# ================================================================ Vorschau
add('vorschau', 'bedienung', HOME, [(PP, '1-200'), (PP, '440-560'), (README, '240-262')],
    ('Wie funktioniert die Vorschau im Video-Cutter?',
     ['vorschau', 'abspielen', 'preview', 'play', 'pause', 'player', 'ansehen', 'volle auflösung', 'raster', 'drittel', 'gesamtlautstärke', 'ruckelt', 'lädt'],
     tx('''Die Vorschau über der Timeline zeigt das Ergebnis so, wie es exportiert wird. Sie wird auf dem Server in Abschnitten von vier Sekunden gerechnet („Vorschau wird auf dem Server gerendert …“) und im Browser aneinandergehängt. Nach einer Änderung werden nur die betroffenen Abschnitte neu gerechnet.
     Bedienung: Abspielen/Pause mit dem Knopf, der Leertaste oder einem Klick ins Bild; „Zum Anfang“ (Pos1) und „Zum Ende“ (Ende). Mit − und + verschieben Sie den Abspielkopf bei angehaltener Wiedergabe um wenige Millisekunden.
     Einstellungen: „Raster“ blendet Drittel-Linien ein (nur in der Vorschau, nicht in der Datei). „Volle Auflösung“ rechnet die Vorschau in Exportgröße; das dauert deutlich länger, sonst ist sie höchstens 540 Pixel hoch. Die Gesamtlautstärke in Prozent wirkt auf Vorschau und Exportdatei.''')),
    ('How does the preview work in the Video Cutter?',
     ['preview', 'play', 'pause', 'player', 'watch', 'full resolution', 'grid', 'thirds', 'master volume', 'stutters', 'loading'],
     tx('''The preview above the timeline shows the result as it will be exported. It is rendered on the server in four-second segments (“Rendering the preview on the server …”) and joined in the browser. After a change, only the affected segments are rendered again.
     Controls: play/pause with the button, the space bar or a click on the picture; “To the start” (Home) and “To the end” (End). With − and + you move the playhead by a few milliseconds while playback is paused.
     Settings: “Grid” shows rule-of-thirds lines (only in the preview, not in the file). “Full resolution” renders the preview at export size; this takes much longer, otherwise it is at most 540 pixels high. The master volume in percent applies to preview and exported file.''')))

add('projektformat', 'bedienung', HOME, [('src/components/timeline/ProjectSettings.vue', '20-148'), ('src/timeline/formats.ts', '20-80'), (OPS, '37-50')],
    ('Wie stelle ich Format, Seitenverhältnis und Bildrate ein (z. B. 9:16 für Reels)?',
     ['format', 'seitenverhältnis', 'hochformat', 'querformat', 'quadrat', '9:16', '16:9', '1:1', '4:5', 'reels', 'tiktok', 'shorts', 'instagram', 'bildrate', 'fps', 'bilder/s', 'auflösung', 'hintergrund', 'hintergrundfarbe', '4k'],
     tx('''Format und Bildrate stellen Sie oben im Editor ein:
     - Format: Größen für Hochformat (z. B. 1080 × 1920 für Instagram Reel, TikTok, YouTube Shorts; 1080 × 1350 für 4:5), Quadrat (1080 × 1080) und Querformat (z. B. 1920 × 1080, 1280 × 720, 2560 × 1440, 3840 × 2160 für 4K). Weicht das erste Video davon ab, steht seine Größe als „Eigenes Format“ zur Wahl.
     - Bilder/s: 24, 25, 30, 50 oder 60.
     - Hintergrund: Farbe hinter den Clips, sichtbar an Rändern und in Lücken.
     Ohne Video startet ein Projekt mit 1920 × 1080 und 30 Bildern/s; das erste Video übernimmt seine eigene Größe und Bildrate. Clips mit anderem Seitenverhältnis werden eingepasst, die Ränder zeigen den Hintergrund. Um ein Bild ganz auszufüllen, nutzen Sie im Feld „Clip“ „Zuschneiden“. Alle Änderungen lassen sich rückgängig machen.''')),
    ('How do I set the format, aspect ratio and frame rate (e.g. 9:16 for Reels)?',
     ['format', 'aspect ratio', 'portrait', 'landscape', 'square', '9:16', '16:9', '1:1', '4:5', 'reels', 'tiktok', 'shorts', 'instagram', 'frame rate', 'fps', 'frames/s', 'resolution', 'background', 'background colour', '4k'],
     tx('''You set format and frame rate at the top of the editor:
     - Format: sizes for portrait (e.g. 1080 × 1920 for Instagram Reel, TikTok, YouTube Shorts; 1080 × 1350 for 4:5), square (1080 × 1080) and landscape (e.g. 1920 × 1080, 1280 × 720, 2560 × 1440, 3840 × 2160 for 4K). If the first video differs, its size is offered as “Custom format”.
     - Frames/s: 24, 25, 30, 50 or 60.
     - Background: colour behind the clips, visible at edges and in gaps.
     Without a video a project starts at 1920 × 1080 and 30 frames/s; the first video brings its own size and frame rate. Clips with a different aspect ratio are fitted in, the edges show the background. To fill the picture completely, use “Crop” in the “Clip” panel. All changes can be undone.''')))

# ================================================================ Clip-Feld
add('tempo', 'bedienung', HOME, [(CI, '480-620'), ('src/lib/clipSpeed.ts', '1-45'), ('src/timeline/model/time.ts', '8-10'), (TV, '740-760')],
    ('Wie mache ich einen Clip schneller oder langsamer (Zeitlupe, Zeitraffer)?',
     ['tempo', 'geschwindigkeit', 'schneller', 'langsamer', 'zeitlupe', 'zeitraffer', 'slow motion', 'speed', 'beschleunigen', 'tempo dehnen', 'tonhöhe'],
     tx('''Markieren Sie den Clip auf der Timeline. In der Seitenleiste erscheint das Feld „Clip“ mit dem Regler „Tempo“: von etwa 0,29× (langsamer) über „normal“ bis 3,5× (schneller). Das Tempo gilt für Bild und verknüpften Ton gemeinsam; die Tonhöhe bleibt gleich.
     Schneller macht den Clip kürzer, langsamer länger. Wäre für einen langsameren Clip kein Platz, schalten Sie „Folgende Clips mitverschieben“ ein; dann rücken die späteren Clips auf allen nicht gesperrten Spuren mit.
     Alternative: Ist oben „Tempo dehnen“ eingeschaltet (oder halten Sie beim Ziehen die Alt-Taste), ändert das Ziehen am Clip-Rand das Tempo statt die Länge. So passt ein Clip genau in eine Lücke. Möglich sind dabei 0,25× bis 4×.''')),
    ('How do I make a clip faster or slower (slow motion, time-lapse)?',
     ['speed', 'faster', 'slower', 'slow motion', 'time-lapse', 'timelapse', 'speed up', 'stretch speed', 'pitch'],
     tx('''Select the clip on the timeline. The sidebar shows the “Clip” panel with the “Speed” slider: from about 0.29× (slower) through “normal” to 3.5× (faster). The speed applies to picture and linked sound together; the pitch stays the same.
     Faster makes the clip shorter, slower makes it longer. If a slower clip has no room, switch on “Move following clips along”; later clips on all unlocked tracks then move along.
     Alternative: with “Stretch speed” switched on at the top (or holding Alt while dragging), dragging a clip edge changes the speed instead of the length. That way a clip fits a gap exactly. Speeds from 0.25× to 4× are possible this way.''')))

add('lautstaerke', 'bedienung', HOME, [(CI, '620-760'), (OPS, '1137-1230'), ('src/components/timeline/EnvelopeEditor.vue', None)],
    ('Wie ändere ich die Lautstärke eines Clips, blende Ton ein oder aus oder setze eine Lautstärke-Kurve?',
     ['lautstärke', 'lauter', 'leiser', 'volume', 'ton-blende', 'einblenden', 'ausblenden', 'fade', 'fade-in', 'fade-out', 'lautstärke-kurve', 'punkte', 'keyframes ton', 'stumm'],
     tx('''Markieren Sie einen Video- oder Ton-Clip. Im Feld „Clip“ finden Sie:
     - Lautstärke: 0 bis 200 % (100 % = unverändert).
     - Ton-Blende: „Einblenden“ am Anfang und „Ausblenden“ am Ende des Clips, je bis zu 10 Sekunden. Beim Teilen bleibt die Einblendung am ersten, die Ausblendung am letzten Teil.
     - Lautstärke-Kurve: „Punkt am Abspielkopf“ setzt einen Punkt mit eigener Lautstärke (bis 32 Punkte). Dazwischen ändert sich die Lautstärke gleichmäßig. Die Punkte lassen sich auf dem Clip mit der Maus ziehen, ein Doppelklick entfernt einen Punkt, „Kurve entfernen“ alle. Die Kurve wirkt zusätzlich zum Regler „Lautstärke“.
     Eine ganze Spur schalten Sie im Spurkopf stumm. Die Lautstärke des fertigen Films gleicht „Lautstärke angleichen“ im Export-Dialog an.''')),
    ('How do I change a clip’s volume, fade audio in or out, or set a volume curve?',
     ['volume', 'louder', 'quieter', 'audio fade', 'fade in', 'fade out', 'fade', 'volume curve', 'points', 'audio keyframes', 'mute'],
     tx('''Select a video or audio clip. The “Clip” panel offers:
     - Volume: 0 to 200 % (100 % = unchanged).
     - Audio fade: “Fade in” at the start and “Fade out” at the end of the clip, up to 10 seconds each. When splitting, the fade-in stays on the first part and the fade-out on the last.
     - Volume curve: “Point at playhead” sets a point with its own volume (up to 32 points). In between, the volume changes evenly. You can drag the points on the clip with the mouse, a double-click removes a point, “Remove curve” removes all. The curve works on top of the “Volume” slider.
     You mute a whole track in its track header. “Normalize loudness” in the export dialog evens out the loudness of the finished film.''')))

add('absenken', 'bedienung', HOME, [('src/components/timeline/TrackHeader.vue', None), (README, '455-465')],
    ('Wie wird die Musik automatisch leiser, wenn jemand spricht (Ducking)?',
     ['absenken', 'ducking', 'musik leiser', 'automatisch leiser', 'sprache', 'hintergrundmusik', 'sprecher', 'voice-over', '🔉'],
     tx('''Dafür gibt es das automatische Absenken einer Ton-Spur:
     1. Legen Sie die Musik auf eine eigene Ton-Spur.
     2. Klicken Sie im Spurkopf dieser Spur auf 🔉 („Automatisch absenken“).
     3. Stellen Sie daneben die Stärke ein (5 bis 100 %, Voreinstellung 70 %).
     Solange auf einer anderen hörbaren Ton-Spur etwas zu hören ist, etwa Sprache oder eine Sprachaufnahme, wird die Musik um diesen Anteil leiser. Ohne andere Spur mit Ton bleibt alles unverändert. Die Wirkung hören Sie in der Vorschau und im Export.''')),
    ('How does music get quieter automatically when someone speaks (ducking)?',
     ['ducking', 'auto-duck', 'music quieter', 'automatically quieter', 'speech', 'background music', 'voice', 'voice-over', '🔉'],
     tx('''This is what automatic ducking of an audio track is for:
     1. Put the music on its own audio track.
     2. In that track’s header, click 🔉 (“Auto-duck”).
     3. Set the strength next to it (5 to 100 %, default 70 %).
     While something is audible on another audible audio track, such as speech or a voice recording, the music gets quieter by that amount. Without another track with sound nothing changes. You hear the effect in the preview and in the export.''')))

add('zuschneiden', 'bedienung', HOME, [(CI, '760-860'), ('src/components/timeline/CropFrame.vue', None)],
    ('Wie schneide ich den Bildrand eines Videos weg (Bildausschnitt, Crop)?',
     ['zuschneiden', 'crop', 'bildausschnitt', 'ränder', 'rand wegschneiden', 'ausschnitt', 'schwarze balken', 'balken entfernen', 'vergrößern'],
     tx('''Markieren Sie den Video-Clip. Unter „Zuschneiden“ im Feld „Clip“ nehmen vier Regler (Links, Rechts, Oben, Unten) Ränder des Videos weg; mindestens 10 % des Bildes bleiben sichtbar. Der Rest wird ins Projektformat eingepasst.
     Bequemer geht es mit „✂ Bildausschnitt in der Vorschau wählen“: In der Vorschau erscheint das ganze Bild des Clips mit einem Rechteck, das Sie ziehen oder an den Punkten in der Größe ändern. „✓ Ausschnitt fertig“ übernimmt ihn; daneben steht die Größe in Pixeln. „Zuschnitt zurücksetzen“ macht alles rückgängig.
     So entfernen Sie zum Beispiel schwarze Balken oder machen aus einem Querformat-Video einen Hochformat-Ausschnitt.''')),
    ('How do I cut away the edges of a video (crop)?',
     ['crop', 'crop area', 'edges', 'cut away edges', 'selection', 'black bars', 'remove bars', 'zoom in'],
     tx('''Select the video clip. Under “Crop” in the “Clip” panel, four sliders (Left, Right, Top, Bottom) take away edges of the video; at least 10 % of the picture stays visible. The rest is fitted into the project format.
     It is easier with “✂ Choose crop in the preview”: the preview shows the clip’s whole picture with a rectangle that you drag or resize at its handles. “✓ Crop done” applies it; its size in pixels is shown next to it. “Reset crop” undoes everything.
     This way you can, for example, remove black bars or turn a landscape video into a portrait crop.''')))

add('farbkorrektur', 'bedienung', HOME, [(CI, '860-900'), (README, '467-472')],
    ('Wie ändere ich Helligkeit, Kontrast oder Sättigung (Schwarzweiß)?',
     ['farbkorrektur', 'helligkeit', 'kontrast', 'sättigung', 'schwarzweiß', 'schwarz-weiß', 'farbe', 'heller', 'dunkler', 'farben'],
     tx('''Markieren Sie den Video-Clip und öffnen Sie im Feld „Clip“ den Bereich „Farbkorrektur“. Dort gibt es die Regler „Helligkeit“, „Kontrast“ und „Sättigung“. 0 lässt das Bild unverändert; „Sättigung“ auf −100 ergibt Schwarzweiß. „Farbkorrektur zurücksetzen“ stellt alles auf 0.
     Die Korrektur gilt nur für diesen Clip. Ein Clip mit Farbkorrektur lässt sich nicht verlustfrei exportieren.''')),
    ('How do I change brightness, contrast or saturation (black and white)?',
     ['colour correction', 'color correction', 'brightness', 'contrast', 'saturation', 'black and white', 'colour', 'color', 'brighter', 'darker'],
     tx('''Select the video clip and open “Colour correction” in the “Clip” panel. It has the sliders “Brightness”, “Contrast” and “Saturation”. 0 leaves the picture unchanged; “Saturation” at −100 gives black and white. “Reset colour correction” sets everything back to 0.
     The correction only applies to this clip. A clip with colour correction cannot be exported losslessly.''')))

add('bild-in-bild', 'bedienung', HOME, [(CI, '900-1000'), ('src/components/timeline/PositionFrame.vue', None), (README, '473-485'), (README, '410-430')],
    ('Wie lege ich ein Video verkleinert ins Bild (Bild-in-Bild) und bewege es mit Keyframes?',
     ['bild-in-bild', 'bild in bild', 'bild-in-bild machen', 'pip', 'picture in picture', 'verkleinern', 'ecke', 'überlagern', 'deckkraft', 'keyframe', 'keyframes', 'bewegen', 'animieren', 'zoom', 'weiche bewegung'],
     tx('''Legen Sie das zweite Video auf eine höhere Video-Spur und markieren Sie es. Unter „Bild-in-Bild“ im Feld „Clip“ stellen Sie „Größe“, „Deckkraft“, „Waagerecht“ und „Senkrecht“ ein; „In die Ecke“ legt es oben links, oben rechts, unten links oder unten rechts ab. Darunter ist zu sehen, was auf den tieferen Video-Spuren liegt. In der Vorschau lässt sich der verkleinerte Clip auch ziehen; der Griff unten rechts ändert die Größe. „Volle Größe und Deckkraft“ setzt zurück.
     Bewegung: „◆ Keyframe am Abspielkopf“ setzt den ersten Keyframe. Dann den Abspielkopf versetzen und Größe, Lage oder Deckkraft ändern, schon entsteht der nächste Keyframe (bis 32). Dazwischen ändert sich alles gleichmäßig; „Weiche Bewegung“ lässt es sanft anlaufen und abbremsen. Rauten auf dem Clip zeigen die Keyframes. So lässt sich ein Clip auch ein- und ausblenden.''')),
    ('How do I put a smaller video into the picture (picture-in-picture) and move it with keyframes?',
     ['picture-in-picture', 'picture in picture', 'pip', 'scale down', 'corner', 'overlay', 'opacity', 'keyframe', 'keyframes', 'move', 'animate', 'zoom', 'smooth motion'],
     tx('''Put the second video on a higher video track and select it. Under “Picture-in-picture” in the “Clip” panel you set “Size”, “Opacity”, “Horizontal” and “Vertical”; “To a corner” places it top left, top right, bottom left or bottom right. Below it you see what is on the lower video tracks. In the preview you can also drag the scaled-down clip; the handle at the bottom right resizes it. “Full size and opacity” resets it.
     Motion: “◆ Keyframe at the playhead” sets the first keyframe. Then move the playhead and change size, position or opacity, and the next keyframe appears by itself (up to 32). In between everything changes evenly; “Smooth motion” makes it ease in and out. Diamonds on the clip show the keyframes. This also lets you fade a clip in and out.''')))

add('uebergaenge', 'bedienung', HOME, [(CI, '1000-1044'), (README, '378-395'), (OPS, '1051-1120')],
    ('Wie füge ich Übergänge zwischen Clips ein (Überblenden)?',
     ['übergang', 'übergänge', 'überblenden', 'blende', 'transition', 'einblenden', 'ausblenden', 'gleiten', 'zoomen', 'umklappen', 'fade', 'standbild', 'letztes bild halten', 'schwarzblende'],
     tx('''Übergänge setzen Sie am Anfang eines Video-Clips: Clip markieren, im Feld „Clip“ unter „Übergang am Anfang“ die „Art“ wählen (Ein-/Ausblenden, Gleiten, Zoomen oder Umklappen) und die „Dauer“ einstellen (bis 10 Sekunden). Der Übergang kommt vom vorigen Clip derselben Spur, sonst aus dem Hintergrund. Die Länge der Timeline bleibt gleich.
     Weitere Möglichkeiten im selben Feld:
     - „Bild am Clip-Ende ausblenden“: Das Bild blendet am Ende aus, auf der untersten Spur in den Hintergrund (etwa eine Schwarzblende bei schwarzem Hintergrund).
     - „Letztes Bild halten bis zum nächsten Clip“: Eine Lücke danach zeigt das letzte Bild als Standbild statt des Hintergrunds.
     Der Ton wird nicht automatisch geblendet; dafür nutzen Sie die Ton-Blende des Ton-Clips.''')),
    ('How do I add transitions between clips (crossfade)?',
     ['transition', 'transitions', 'crossfade', 'dissolve', 'fade', 'fade in', 'fade out', 'slide', 'zoom', 'flip', 'still frame', 'hold last frame', 'fade to black'],
     tx('''You set transitions at the start of a video clip: select the clip, choose the “Type” under “Transition at the start” in the “Clip” panel (Fade in/out, Slide, Zoom or Flip) and set the “Duration” (up to 10 seconds). The transition comes from the previous clip on the same track, otherwise from the background. The timeline length stays the same.
     More options in the same panel:
     - “Fade the picture out at the end of the clip”: the picture fades out at the end, on the lowest track into the background (for example a fade to black with a black background).
     - “Hold the last frame until the next clip”: a gap afterwards shows the last frame as a still instead of the background.
     The sound is not faded automatically; use the audio fade of the audio clip for that.''')))

add('zeitlich-verschieben', 'bedienung', HOME, [('src/components/timeline/ClipNudge.vue', None)],
    ('Wie verschiebe ich einen Clip millisekundengenau?',
     ['zeitlich verschieben', 'genau verschieben', 'millisekunden', 'feinjustieren', 'nudge', 'versatz', 'synchron', 'lippensynchron', 'anfang an abspielkopf', 'ende an abspielkopf'],
     tx('''Markieren Sie den Clip. Das Feld „Zeitlich verschieben“ in der Seitenleiste zeigt, wo er liegt, und hat Knöpfe in Millisekunden-Schritten: rot verschiebt nach früher, grün nach später.
     „Anfang an Abspielkopf“ bzw. „Ende an Abspielkopf“ setzt den Clip so, dass Anfang oder Ende genau am Abspielkopf liegt. Mit „Ganze Spur mitverschieben“ wandern alle Clips der Spur mit, etwa um Ton und Bild gegeneinander zu synchronisieren.
     Liegt ein anderer Clip im Weg, wird nichts verschoben; mit „Nachbarn kürzen, wenn sie im Weg sind“ macht der Nachbar Platz. Vor 0:00 lässt sich nichts schieben.''')),
    ('How do I move a clip with millisecond precision?',
     ['move in time', 'move precisely', 'milliseconds', 'fine-tune', 'nudge', 'offset', 'sync', 'lip sync', 'start at playhead', 'end at playhead'],
     tx('''Select the clip. The “Move in time” panel in the sidebar shows where it sits and has buttons in millisecond steps: red moves earlier, green later.
     “Start at playhead” or “End at playhead” places the clip so that its start or end is exactly at the playhead. With “Move the whole track” all clips on the track move along, for example to sync sound and picture against each other.
     If another clip is in the way, nothing is moved; with “Shorten neighbours that are in the way” the neighbour makes room. Nothing can be moved before 0:00.''')))

# ================================================================ Texte und Grafiken
add('text', 'bedienung', HOME, [(TI, '1-527'), ('src/lib/textOverlay.ts', '10-200'), (README, '497-505')],
    ('Wie füge ich einen Text oder Titel ins Video ein?',
     ['text', 'titel', 'schrift', 'einblenden', 'beschriftung', 'überschrift', 'textfarbe', 'schriftart', 'kontur', 'schatten', 'box', 'animation', 'schreibmaschine', 'textposition', '+ text'],
     tx('''Setzen Sie den Abspielkopf an die gewünschte Stelle und klicken Sie in der Werkzeugleiste der Timeline auf „+ Text“. Es entsteht ein Text-Clip auf einer Ebene über allen Videos. Wann und wie lange der Text erscheint, ändern Sie am Clip auf der Timeline (ziehen, kürzen).
     Im Feld „Text bearbeiten“ stellen Sie ein: den Text (bis 300 Zeichen), „Schrift“ (Roboto, Montserrat, Bebas Neue, Lora, Pacifico und weitere), „Größe“, „Textfarbe“, „Stil“ (Kontur, Box, Schatten oder Ohne) mit „Akzentfarbe“, „Deckkraft“, „Buchstabenabstand“, „Einblenden“ und „Ausblenden“ mit Tempo (z. B. Hereingleiten, Heranzoomen, Aufploppen, Schreibmaschine) sowie die „Position“.
     Den Text verschieben Sie in der Vorschau direkt mit der Maus (mit Umschalt fein) oder mit den Pfeiltasten. Texte liegen immer über Formen und Bildern.''')),
    ('How do I add a text or title to the video?',
     ['text', 'title', 'font', 'caption', 'heading', 'text colour', 'typeface', 'outline', 'shadow', 'box', 'animation', 'typewriter', 'text position', '+ text'],
     tx('''Put the playhead where you want it and click “+ Text” in the timeline toolbar. A text clip appears on a layer above all videos. When and how long the text shows, you change on the clip on the timeline (drag, trim).
     In the “Edit text” panel you set: the text (up to 300 characters), “Font” (Roboto, Montserrat, Bebas Neue, Lora, Pacifico and more), “Size”, “Text colour”, “Style” (Outline, Box, Shadow or None) with “Accent colour”, “Opacity”, “Letter spacing”, “Fade in” and “Fade out” with speed (e.g. slide in, zoom in, pop, typewriter) and the “Position”.
     You move the text directly in the preview with the mouse (with Shift for fine steps) or with the arrow keys. Texts are always above shapes and images.''')))

add('text-standard', 'bedienung', HOME, [('src/stores/textDefault.ts', None), (TI, None)],
    ('Wie gebe ich allen Texten das gleiche Aussehen (Text-Standard)?',
     ['text-standard', 'standard', 'alle texte', 'gleiches aussehen', 'vorlage', 'stil übernehmen', 'auf alle texte anwenden', 'untertitel aussehen'],
     tx('''Gestalten Sie einen Text so, wie alle aussehen sollen, und klicken Sie im Feld „Text bearbeiten“ unter „Text-Standard“ auf „Als Standard speichern“. Schrift, Größe, Farben, Stil, Animation und Position gelten dann für alle vorhandenen und neuen Texte.
     „Auf alle Texte anwenden“ setzt später alle Texte des Projekts wieder auf den Standard zurück, „Standard aufheben“ löscht ihn (vorhandene Texte bleiben). Einzelne Texte können Sie trotzdem abweichend gestalten.
     Der Standard wird in Ihrem Browser gespeichert. Praktisch ist das zum Beispiel für Untertitel.''')),
    ('How do I give all texts the same look (text default)?',
     ['text default', 'default', 'all texts', 'same look', 'template', 'apply style', 'apply to all texts', 'subtitle style'],
     tx('''Design one text the way all of them should look and click “Save as default” under “Text default” in the “Edit text” panel. Font, size, colours, style, animation and position then apply to all existing and new texts.
     “Apply to all texts” later resets all texts of the project to the default, “Remove default” deletes it (existing texts stay). You can still design individual texts differently.
     The default is stored in your browser. This is handy for subtitles, for example.''')))

add('text-keyframes', 'bedienung', HOME, [('src/components/timeline/OverlayKeys.vue', None), (README, '397-425')],
    ('Wie bewege ich Texte, Formen oder Bilder durchs Bild (Keyframes)?',
     ['keyframe', 'keyframes', 'bewegung', 'bewegen', 'animieren', 'animation', 'wandern', 'größe ändern', 'zoom', 'weich', 'größe am abspielkopf'],
     tx('''Texte, Formen, Symbole, Emojis und Bilder lassen sich mit Keyframes bewegen:
     1. Element markieren und den Abspielkopf an die Startstelle setzen.
     2. Im Feld des Elements „◆ Keyframe am Abspielkopf“ klicken.
     3. Abspielkopf versetzen und dort Position oder Größe ändern, auch durch Ziehen in der Vorschau oder mit „Größe am Abspielkopf“. Der nächste Keyframe entsteht von selbst (bis 32).
     Dazwischen ändern sich Position und Größe gleichmäßig; die Einstellung für weiche Bewegung lässt sie sanft anlaufen und abbremsen. Die Liste zeigt alle Keyframes zum Anspringen oder Entfernen. Bei Texten werden Hereingleiten und Aufploppen mit Keyframes zu einfachem Einblenden.''')),
    ('How do I move texts, shapes or images across the picture (keyframes)?',
     ['keyframe', 'keyframes', 'motion', 'move', 'animate', 'animation', 'travel', 'resize', 'zoom', 'smooth', 'size at the playhead'],
     tx('''Texts, shapes, symbols, emojis and images can be moved with keyframes:
     1. Select the element and put the playhead at the starting point.
     2. In the element’s panel click “◆ Keyframe at the playhead”.
     3. Move the playhead and change position or size there, also by dragging in the preview or with “Size at the playhead”. The next keyframe appears by itself (up to 32).
     In between, position and size change evenly; the smooth-motion setting makes them ease in and out. The list shows all keyframes to jump to or remove. For texts, slide-in and pop become a simple fade-in once keyframes are used.''')))

add('formen-emojis', 'bedienung', HOME, [(GI, '1-706'), ('src/components/timeline/GraphicGallery.vue', None)],
    ('Wie füge ich Formen, Pfeile, Symbole oder Emojis ein?',
     ['form', 'formen', 'pfeil', 'rechteck', 'kreis', 'ellipse', 'sprechblase', 'linie', 'symbol', 'symbole', 'emoji', 'emojis', 'stern', 'herz', 'häkchen', 'mauszeiger', 'grafik', 'dauer-animation', 'pulsieren'],
     tx('''Setzen Sie den Abspielkopf an die Stelle und klicken Sie auf „+ Form / Emoji“. Zur Wahl stehen:
     - Formen & Linien: Rechteck, Kreis / Ellipse, Sprechblase, Linie, Pfeil
     - Symbole: Häkchen, Kreuz, Plus, Stern, Herz, Mauszeiger, Ausrufezeichen, Blockpfeil
     - Emojis, auch ein eigenes über „Eigenes Emoji einfügen …“
     Das Element erscheint in der Bildmitte auf einer Ebene. In seinem Feld stellen Sie Größe, Drehung, Kontur, Füllung, Ecken abrunden und Deckkraft ein; Größen gelten in % der Bildhöhe. Dazu kommen „Animation (Ein-/Ausblenden)“ und eine „Dauer-Animation“ (Pulsieren, Wackeln, Drehen, Schweben, Blinken). „Duplizieren“ kopiert es. Verschieben geht per Maus in der Vorschau oder mit den Pfeiltasten.''')),
    ('How do I add shapes, arrows, symbols or emojis?',
     ['shape', 'shapes', 'arrow', 'rectangle', 'circle', 'ellipse', 'speech bubble', 'line', 'symbol', 'symbols', 'emoji', 'emojis', 'star', 'heart', 'check mark', 'mouse pointer', 'graphic', 'continuous animation', 'pulse'],
     tx('''Put the playhead at the spot and click “+ Shape / emoji”. You can choose:
     - Shapes & lines: rectangle, circle / ellipse, speech bubble, line, arrow
     - Symbols: check mark, cross, plus, star, heart, mouse pointer, exclamation mark, block arrow
     - Emojis, including your own via “Insert your own emoji …”
     The element appears in the centre of the picture on a layer. In its panel you set size, rotation, outline, fill, rounded corners and opacity; sizes are in % of the picture height. There is also “Animation (in/out)” and a “Continuous animation” (pulse, wobble, spin, float, blink). “Duplicate” copies it. You move it with the mouse in the preview or with the arrow keys.''')))

add('bild-einfuegen', 'bedienung', HOME, [(TV, '820-840'), ('src/lib/imageAssets.ts', '15-120'), (GI, None), (README, '290-298')],
    ('Wie füge ich ein eigenes Bild oder Logo ins Video ein?',
     ['bild', 'logo', 'eigenes bild', 'wasserzeichen einfügen', 'png', 'transparent', 'foto einfügen', 'bild einfügen', '+ bild', 'rahmen', 'spiegeln'],
     tx('''Klicken Sie in der Werkzeugleiste der Timeline auf „+ Bild“ und wählen Sie ein JPEG, PNG oder WebP (höchstens 30 MB, höchstens 12.000 Pixel Kantenlänge). Das Bild erscheint am Abspielkopf auf einer Ebene über den Videos; durchsichtige Bereiche von PNG und WebP bleiben erhalten. Alternativ legen Sie ein hochgeladenes Bild aus der Medienliste mit „+ Timeline“ ab.
     Im Feld des Bildes stellen Sie Breite, Drehung, „Rahmen“, Ecken, „Deckkraft“, „Zuschneiden“, „Spiegeln“ und „Schatten“ ein. „An Bildfläche“ passt es ganz ein („Anpassen“), füllt das Bild („Ausfüllen“) oder zieht es auf die Fläche („Strecken“). Bilder liegen unter Texten.
     Zeigt ein Clip „⚠ Bild fehlt“, ist die Bilddatei nicht mehr geladen: Clip löschen und das Bild neu einfügen.''')),
    ('How do I add my own image or logo to the video?',
     ['image', 'logo', 'own image', 'add watermark', 'png', 'transparent', 'insert photo', 'insert image', '+ image', 'border', 'mirror'],
     tx('''Click “+ Image” in the timeline toolbar and choose a JPEG, PNG or WebP (at most 30 MB, at most 12,000 pixels per side). The image appears at the playhead on a layer above the videos; transparent areas of PNG and WebP are kept. Alternatively, put an uploaded image from the media list on the timeline with “+ Timeline”.
     In the image’s panel you set width, rotation, “Border”, corners, “Opacity”, “Crop”, “Mirror” and “Shadow”. The frame-fit options fit it in completely (“Fit”), fill the picture (“Fill”) or pull it onto the frame (“Stretch”). Images sit below texts.
     If a clip shows “⚠ Image missing”, the image file is no longer loaded: delete the clip and insert the image again.''')))

add('bild-clip', 'bedienung', HOME, [('src/components/timeline/StillClipForm.vue', '1-362'), ('src/lib/stillClip.ts', '10-45'), (MEDIA, '145-190')],
    ('Wie erstelle ich einen Bild-Clip, eine Titelkarte oder eine farbige Fläche?',
     ['bild-clip', 'titelkarte', 'standbild', 'farbfläche', 'farbige fläche', 'schwarzbild', 'intro', 'outro', 'hintergrundbild', 'foto als video', 'bild als clip'],
     tx('''In der Medienliste öffnet „+ Bild-Clip / KI-Bild / KI-Video“ ein Formular:
     1. Mit „Hintergrundbild wählen …“ ein Bild (JPEG, PNG oder WebP, höchstens 30 MB) wählen, oder ohne Bild nur eine Hintergrundfarbe verwenden.
     2. „Darstellung“ wählen: „Ganzes Bild (Rand in Farbe)“, „Fläche füllen (zuschneiden)“ oder „Ganzes Bild, unscharfer Rand“.
     3. Hintergrundfarbe und „Dauer (Sekunden)“ einstellen (0,5 bis 600 Sekunden, Voreinstellung 5).
     4. „Bild-Clip erstellen“: Der Server macht daraus ein Video im Projektformat ohne Ton; es erscheint in der Medienliste. Mit „+ Timeline“ legen Sie es ab.
     Der Clip verhält sich wie ein Video. Länger als beim Erstellen eingestellt wird er nicht, wählen Sie die Dauer also lieber großzügig. Text darauf setzen Sie mit „+ Text“.''')),
    ('How do I create an image clip, a title card or a coloured background?',
     ['image clip', 'title card', 'still', 'colour background', 'coloured background', 'black frame', 'intro', 'outro', 'background image', 'photo as video', 'image as clip'],
     tx('''In the media list, “+ Image clip / AI image / AI video” opens a form:
     1. Choose an image with “Choose background image …” (JPEG, PNG or WebP, at most 30 MB), or use only a background colour without an image.
     2. Choose the “Display”: “Whole image (coloured border)”, “Fill area (crop)” or “Whole image, blurred border”.
     3. Set the background colour and “Duration (seconds)” (0.5 to 600 seconds, default 5).
     4. “Create image clip”: the server turns it into a video in the project format without sound; it appears in the media list. Put it on the timeline with “+ Timeline”.
     The clip behaves like a video. It cannot get longer than set when creating it, so choose a generous duration. Add text on top with “+ Text”.''')))

# ================================================================ Ton
add('musik', 'bedienung', HOME, [(README, '300-320'), (CI, '700-760'), (OPS, '1430-1490')],
    ('Wie lege ich Musik unter das Video und wiederhole sie bis zum Ende?',
     ['musik', 'hintergrundmusik', 'song', 'lied', 'mp3 einfügen', 'ton hinzufügen', 'audio hinzufügen', 'schleife', 'loop', 'wiederholen', 'bis zum ende wiederholen', 'musik kürzen'],
     tx('''Laden Sie die Musikdatei (z. B. MP3, M4A, WAV) in der Medienliste hoch und klicken Sie „+ Timeline“. Die erste Tondatei kommt auf eine eigene Musik-Spur ab 0:00, weitere dahinter.
     Kürzen, teilen, Lautstärke, Ton-Blende und Tempo funktionieren wie bei jedem Ton-Clip. Ist die Musik zu lang, kürzen Sie sie am Ende auf die Länge des Videos und setzen eine Ausblendung.
     Ist sie zu kurz, markieren Sie den Ton-Clip und klicken im Feld „Clip“ auf „Bis zum Ende wiederholen“: Es entstehen Kopien direkt dahinter bis zum Ende der übrigen Spuren; die letzte wird passend gekürzt und die Ausblendung wandert ans Ende.
     Damit die Musik leiser wird, wenn jemand spricht, schalten Sie im Spurkopf das automatische Absenken ein.''')),
    ('How do I put music under the video and repeat it to the end?',
     ['music', 'background music', 'song', 'track', 'add music file', 'add sound', 'add audio', 'loop', 'repeat', 'repeat until the end', 'shorten music'],
     tx('''Upload the music file (e.g. M4A, WAV, MP3) in the media list and click “+ Timeline”. The first audio file goes on its own music track from 0:00, further ones behind it.
     Trimming, splitting, volume, audio fade and speed work like on any audio clip. If the music is too long, trim its end to the length of the video and add a fade-out.
     If it is too short, select the audio clip and click “Repeat until the end” in the “Clip” panel: copies are placed right behind it up to the end of the other tracks; the last one is trimmed to fit and the fade-out moves to the end.
     To make the music quieter while someone speaks, switch on auto-ducking in the track header.''')))

add('sprachaufnahme', 'bedienung', HOME, [('src/components/timeline/VoiceRecorder.vue', '1-295'), ('src/lib/voiceRecording.ts', None), (README, '427-437')],
    ('Wie nehme ich meine Stimme mit dem Mikrofon auf (Voice-over)?',
     ['sprachaufnahme', 'mikrofon', 'aufnehmen', 'aufnahme', 'stimme', 'voice-over', 'kommentar', 'sprechen', 'vertonen', '🎙'],
     tx('''Setzen Sie den Abspielkopf an die Stelle, an der die Aufnahme beginnen soll, und klicken Sie in der Medienliste auf „🎙 Sprachaufnahme“. Der Browser fragt nach dem Mikrofon; erlauben Sie den Zugriff. Während der Aufnahme sehen Sie den Pegel; „Stopp“ beendet sie, „Verwerfen“ verwirft sie.
     Die Aufnahme wird als WAV-Datei hochgeladen und landet dort, wo der Abspielkopf beim Start stand, auf einer freien Ton-Spur. Eine Aufnahme darf höchstens 10 Minuten lang sein. Läuft dabei die Vorschau, tragen Sie am besten Kopfhörer.
     Die Aufnahme braucht eine sichere Verbindung (HTTPS) und einen Browser, der mit dem Mikrofon aufnehmen kann.''')),
    ('How do I record my voice with the microphone (voice-over)?',
     ['voice recording', 'microphone', 'record', 'recording', 'voice', 'voice-over', 'commentary', 'narration', 'speak', '🎙'],
     tx('''Put the playhead where the recording should start and click “🎙 Voice recording” in the media list. The browser asks for the microphone; allow access. While recording you see the level; “Stop” ends it, “Discard” throws it away.
     The recording is uploaded as a WAV file and lands where the playhead was at the start, on a free audio track. A recording may be at most 10 minutes long. If the preview plays at the same time, it is best to wear headphones.
     Recording needs a secure connection (HTTPS) and a browser that can record from the microphone.''')))

add('ton-ordner', 'bedienung', HOME, [('src/components/timeline/AudioFolder.vue', '1-366'), (CFG, '120-128'), (CI, None)],
    ('Was ist der Ton-Ordner (MP3) und wie speichere ich einen Ton-Clip als MP3?',
     ['ton-ordner', 'mp3', 'als mp3 speichern', 'ton speichern', 'audio exportieren', 'mp3 exportieren', 'nur ton', 'tonspur herunterladen'],
     tx('''Mit dem Ton-Ordner speichern Sie einzelne Ton-Clips als MP3:
     1. Ton-Clip auf der Timeline markieren.
     2. Im Feld „Clip“ auf „💾 Als MP3 im Ton-Ordner speichern“ klicken. Gespeichert wird genau dieser Clip mit Bereich, Tempo, Lautstärke, Kurve und Blende.
     Im Bereich „Ton-Ordner (MP3)“ der Seitenleiste können Sie die MP3s abspielen, herunterladen, mit „+ Timeline“ wieder einfügen oder mit „Vom Server löschen“ (zweiter Klick bestätigt) entfernen. Die Anzeige „… von … belegt“ zeigt den Platz.
     Die MP3s bleiben dauerhaft auf dem Server, auch nach Neuladen der Seite, bis sie gelöscht werden. Der Ton-Ordner gehört zu diesem Browser; in einem anderen Browser oder auf einem anderen Gerät ist er leer.''')),
    ('What is the audio folder (MP3) and how do I save an audio clip as MP3?',
     ['audio folder', 'mp3', 'save as mp3', 'save audio', 'export audio', 'export mp3', 'audio only', 'download audio track'],
     tx('''The audio folder saves single audio clips as MP3:
     1. Select an audio clip on the timeline.
     2. In the “Clip” panel click “💾 Save as MP3 in the audio folder”. Exactly this clip is saved, with range, speed, volume, curve and fade.
     In the “Audio folder (MP3)” section of the sidebar you can play the MP3s, download them, insert them again with “+ Timeline” or remove them with “Delete from server” (a second click confirms). The “… of … used” display shows the space.
     The MP3s stay on the server permanently, also after reloading the page, until they are deleted. The audio folder belongs to this browser; in another browser or on another device it is empty.''')))

add('takt', 'bedienung', HOME, [('src/components/timeline/BeatPanel.vue', '1-382'), (MEDIA, '280-305')],
    ('Wie schneide ich im Takt der Musik (Beat erkennen)?',
     ['takt', 'beat', 'beats', 'bpm', 'rhythmus', 'im takt schneiden', 'musikvideo', 'raster', 'takt-marker', 'auf den takt', 'schnitt auf beat'],
     tx('''Markieren Sie einen Musik- oder Video-Clip mit Ton und klicken Sie im Bereich „Takt der Musik“ auf „♪ Takt erkennen“. Der Server erkennt die Schläge ohne KI und zeigt etwa „≈ 120 BPM · 240 Schläge“.
     Danach wählen Sie das „Raster“ (halbe Schläge, jeder Schlag, jeder 2. Schlag, jeder Takt, alle 2 Takte), den Startschlag und bei Bedarf eine Verschiebung in Millisekunden. Das Raster erscheint als feine Linien auf der Timeline; Clips und Marker rasten daran ein.
     Aktionen:
     - „Marker auf den Takt setzen“, wahlweise mit Drop-Effekt (Takt-Marker zählen nicht als Kapitel)
     - „Clips auf den Takt legen“: Jeder Clip der gewählten Video-Spur endet am nächsten Rasterpunkt.
     - „An jedem Rasterpunkt teilen“
     Wird kein gleichmäßiger Takt gefunden, erscheint ein Hinweis.''')),
    ('How do I cut to the beat of the music (beat detection)?',
     ['beat', 'beats', 'bpm', 'rhythm', 'cut to the beat', 'music video', 'grid', 'beat markers', 'on the beat', 'beat sync'],
     tx('''Select a music clip or a video clip with sound and click “♪ Detect beat” in the “Music beat” section. The server detects the beats without AI and shows something like “≈ 120 BPM · 240 beats”.
     Then choose the “Grid” (half beats, every beat, every 2nd beat, every bar, every 2 bars), the starting beat and, if needed, a shift in milliseconds. The grid appears as fine lines on the timeline; clips and markers snap to it.
     Actions:
     - “Put markers on the beat”, optionally with a drop effect (beat markers do not count as chapters)
     - “Put clips on the beat”: each clip of the chosen video track ends at the next grid point.
     - “Split at every grid point”
     If no steady beat is found, a notice appears.''')))

# ================================================================ Marker
add('marker-kapitel', 'bedienung', HOME, [(TV, None), ('src/timeline/markers.ts', None), ('server/src/lib/render/chapters.ts', None), (README, '439-450')],
    ('Wie setze ich Marker und Kapitel (z. B. für YouTube)?',
     ['marker', 'kapitel', 'kapitelmarken', 'youtube kapitel', 'kapitelliste', 'kapitelliste kopieren', 'zeitstempel', 'sprungmarke', 'markierung'],
     tx('''„+ Marker“ (Taste M) setzt einen Marker am Abspielkopf; er erscheint als Fähnchen im Lineal. Ein Klick darauf wählt ihn und springt hin, Ziehen verschiebt ihn. In der Marker-Zeile geben Sie einen Namen ein (z. B. „Intro“) oder löschen ihn. Mit den Pfeilen springen Sie zum vorherigen bzw. nächsten Marker. Höchstens 200 Marker sind möglich.
     Kapitel: Beim Export schreibt der Video-Cutter die Marker als Kapitel in die MP4-Datei. Vor dem ersten Marker steht das Kapitel „Anfang“, Marker ohne Namen heißen „Kapitel 1“, „Kapitel 2“ usw.
     „Kapitelliste kopieren“ legt eine Liste „0:00 Name“ in die Zwischenablage, die Sie in die YouTube-Beschreibung einfügen. YouTube zeigt Kapitel erst ab drei Stück und verlangt ein erstes Kapitel bei 0:00.''')),
    ('How do I set markers and chapters (e.g. for YouTube)?',
     ['marker', 'markers', 'chapters', 'chapter marks', 'youtube chapters', 'chapter list', 'copy chapter list', 'timestamps', 'bookmark'],
     tx('''“+ Marker” (key M) sets a marker at the playhead; it appears as a flag in the ruler. A click selects it and jumps there, dragging moves it. In the marker row you enter a name (e.g. “Intro”) or delete it. The arrows jump to the previous or next marker. At most 200 markers are possible.
     Chapters: on export the Video Cutter writes the markers into the MP4 file as chapters. Before the first marker there is a chapter “Anfang” (start), unnamed markers are called “Kapitel 1”, “Kapitel 2” and so on.
     “Copy chapter list” puts a list “0:00 Name” on the clipboard that you paste into the YouTube description. YouTube only shows chapters when there are at least three and requires a first chapter at 0:00.''')))

add('marker-elemente', 'bedienung', HOME, [('src/components/timeline/MarkerEffect.vue', '1-173'), (OPS, '1905-1995')],
    ('Was sind Drop-Effekte und Elemente am Marker?',
     ['drop-effekt', 'effekt', 'blitz', 'farbblitz', 'stroboskop', 'vignette', 'am marker', 'anbinden', 'an marker binden', 'marker effekt'],
     tx('''Ein Marker kann mehr als ein Kapitel sein:
     - Drop-Effekt: Wählen Sie bei einem Marker unter „Drop-Effekt“ „Blitz“, „Farbblitz“, „Stroboskop“ oder „Vignetten-Puls“ und stellen Sie „Farbe“, „Stärke“, „Dauer“ und beim Stroboskop die „Blitze“ je Sekunde ein. Der Effekt liegt ab dem Marker über dem ganzen Bild, gut passend zu einem Beat-Drop.
     - Elemente am Marker: „+ Am Marker …“ setzt einen Text, eine Form, ein Bild oder einen Ton aus der Medienliste genau an den Marker. „Markierte anbinden“ hängt bereits vorhandene Clips an. Angebundene Clips wandern mit, wenn Sie den Marker verschieben. „Vom Marker lösen“ hebt die Bindung auf, der Clip bleibt liegen.
     Ein Marker mit Drop-Effekt verhindert den verlustfreien Export.''')),
    ('What are drop effects and elements at a marker?',
     ['drop effect', 'effect', 'flash', 'colour burst', 'strobe', 'vignette', 'at marker', 'attach', 'bind to marker', 'marker effect'],
     tx('''A marker can be more than a chapter:
     - Drop effect: for a marker, choose “Flash”, “Colour burst”, “Strobe” or “Vignette pulse” under “Drop effect” and set “Colour”, “Strength”, “Duration” and, for strobe, the “Flashes” per second. The effect covers the whole picture from the marker on, which suits a beat drop.
     - Elements at a marker: “+ At marker …” places a text, shape, image or sound from the media list exactly at the marker. “Attach selected” attaches existing clips. Attached clips move along when you move the marker. “Detach from marker” removes the link; the clip stays in place.
     A marker with a drop effect prevents lossless export.''')))

# ================================================================ Export
add('exportieren', 'bedienung', HOME, [(EX, '1-603'), ('server/src/routes/render.ts', '60-198'), ('src/lib/renderApi.ts', None)],
    ('Wie exportiere und speichere ich das fertige Video?',
     ['exportieren', 'export', 'speichern', 'herunterladen', 'download', 'rendern', 'fertig', 'video speichern', 'dateiname', 'qualität', 'mp4 speichern'],
     tx('''Klicken Sie oben rechts auf „Exportieren“. Im Dialog „Video exportieren“ sehen Sie Größe, Bildrate, Länge und das Format „MP4 (H.264 + AAC)“.
     1. „Dateiname“ eingeben (Voreinstellung „projekt“).
     2. „Qualität“ wählen: „Hoch“ (beste Bildqualität, größte Datei), „Standard“ (Voreinstellung) oder „Klein“; bei Bedarf „Verlustfrei (ohne Neu-Kodieren)“.
     3. Optional „Lautstärke angleichen“ (−16 LUFS).
     4. „Export starten“: Der Server rendert das Video („… %“); „Export abbrechen“ stoppt.
     5. „Herunterladen“. In Chrome und Edge öffnet sich ein „Speichern unter“-Dialog, andere Browser laden direkt herunter.
     Wichtig: Nach dem Herunterladen löscht der Server die Datei. Für einen Link zum Teilen wählen Sie „🔗 Link zum Teilen“ vor dem Herunterladen. Der Dialog zeigt außerdem den Qualitäts-Check und wie viele Marker als Kapitel in die Datei kommen.''')),
    ('How do I export and save the finished video?',
     ['export', 'save', 'download', 'render', 'finished', 'save video', 'file name', 'quality', 'save mp4'],
     tx('''Click “Export” at the top right. The “Export video” dialog shows size, frame rate, length and the format “MP4 (H.264 + AAC)”.
     1. Enter the “File name” (default “projekt”).
     2. Choose the “Quality”: “High” (best picture, largest file), “Standard” (default) or “Small”; if needed “Lossless (no re-encoding)”.
     3. Optionally “Normalize loudness” (−16 LUFS).
     4. “Start export”: the server renders the video (“… %”); “Cancel export” stops it.
     5. “Download”. In Chrome and Edge a “Save as” dialog opens, other browsers download directly.
     Important: after the download the server deletes the file. For a share link, choose “🔗 Share link” before downloading. The dialog also shows the quality check and how many markers go into the file as chapters.''')))

add('verlustfrei', 'technik', HOME, [('src/timeline/lossless.ts', None), ('server/src/lib/render/lossless.ts', None), (EX, '55-75')],
    ('Kann ich ohne Qualitätsverlust exportieren (verlustfrei)?',
     ['verlustfrei', 'ohne qualitätsverlust', 'ohne neu kodieren', 'lossless', 'originalqualität', 'qualitätsverlust', 'neu kodieren', 'keyframe', 'schlüsselbild', 'nicht möglich'],
     tx('''Ja, aber nur im einfachsten Fall. „Verlustfrei (ohne Neu-Kodieren)“ im Export-Dialog kopiert Bild und Ton unverändert: sehr schnell, in Originalqualität und im Originalformat (etwa MP4, MOV, WebM oder MKV). Der Anfang liegt am nächsten Schlüsselbild davor und kann deshalb etwas früher beginnen.
     Voraussetzung: genau ein Video-Clip am Anfang der Timeline in Originalgröße, ohne Tempo, Zuschnitt, Farbkorrektur, Bild-in-Bild, Übergang, Texte, Grafiken, Bilder oder Drop-Effekt, und der Ton ist unverändert (oder fehlt). Ist etwas davon im Spiel, nennt der Dialog den Grund, etwa „Nicht möglich: Der Clip ist zugeschnitten.“
     Sonst wird neu kodiert. Mit der Stufe „Hoch“ ist der Unterschied meist kaum sichtbar.''')),
    ('Can I export without quality loss (lossless)?',
     ['lossless', 'without quality loss', 'no re-encoding', 'original quality', 'quality loss', 're-encode', 'keyframe', 'key frame', 'not possible'],
     tx('''Yes, but only in the simplest case. “Lossless (no re-encoding)” in the export dialog copies picture and sound unchanged: very fast, in original quality and in the original format (such as MP4, MOV, WebM or MKV). The start lies at the nearest key frame before it and may therefore begin slightly earlier.
     Requirement: exactly one video clip at the start of the timeline at its original size, without speed change, crop, colour correction, picture-in-picture, transition, texts, graphics, images or drop effect, and the sound is unchanged (or missing). If any of these applies, the dialog names the reason, such as “Not possible: the clip is cropped.”
     Otherwise the video is re-encoded. With “High” quality the difference is usually hardly visible.''')))

add('qualitaets-check', 'bedienung', HOME, [('src/components/timeline/QualityCheck.vue', '1-269'), ('src/timeline/quality.ts', None), ('server/src/routes/quality.ts', None)],
    ('Was zeigt der Qualitäts-Check beim Export?',
     ['qualitäts-check', 'qualitätscheck', 'prüfung', 'warnung', 'hinweis', 'zu leise', 'zu laut', 'übersteuert', 'lufs', 'stille', 'text abgeschnitten', 'sicherer bereich', 'lücke', 'blitzer'],
     tx('''Im Export-Dialog prüft der Qualitäts-Check die Timeline vor dem Rendern und listet Warnungen und Hinweise. Der Server misst dafür den Ton.
     Geprüft wird unter anderem: Ton insgesamt zu leise oder zu laut (üblich sind −16 bis −14 LUFS), übersteuerte Spitzen, kein hörbarer Ton, Stille, deutlich leisere Stellen, abrupt einsetzender oder abbrechender Ton, Texte über dem Bildrand oder außerhalb des sicheren Bereichs (5 % Rand), Texte, die zu kurz zum Lesen sind, Stellen ohne Bild, sehr kurze Clips („Blitzer“) und Sprünge im selben Video.
     „Zeigen“ schließt den Dialog und springt zur Stelle. Gegen zu leisen oder zu lauten Ton hilft „Lautstärke angleichen“. Der Check ist nur ein Hinweis; exportieren können Sie trotzdem.''')),
    ('What does the quality check show when exporting?',
     ['quality check', 'check', 'warning', 'notice', 'too quiet', 'too loud', 'clipping', 'lufs', 'silence', 'text cut off', 'safe area', 'gap', 'flash frame'],
     tx('''In the export dialog the quality check examines the timeline before rendering and lists warnings and notices. The server measures the sound for this.
     It checks, among other things: overall sound too quiet or too loud (usual is −16 to −14 LUFS), clipping peaks, no audible sound, silence, clearly quieter passages, sound starting or stopping abruptly, texts beyond the picture edge or outside the safe area (5 % margin), texts shown too briefly to read, spots without a picture, very short clips (flash frames) and jumps within the same video.
     “Show” closes the dialog and jumps to the spot. “Normalize loudness” helps against sound that is too quiet or too loud. The check is only advice; you can still export.''')))

add('teilen', 'bedienung', HOME, [(EX, '125-170'), ('src/components/timeline/SharedVideos.vue', '1-296'), ('server/src/routes/shares.ts', '40-114'), (CFG, '130-136')],
    ('Wie teile ich ein exportiertes Video per Link?',
     ['teilen', 'link', 'link zum teilen', 'freigeben', 'verschicken', 'senden', 'share', 'geteilte videos', 'link löschen', 'öffentlicher link'],
     tx('''Nach dem Export klicken Sie im Dialog auf „🔗 Link zum Teilen“, und zwar vor dem Herunterladen. Das Video bleibt dann dauerhaft auf dem Server, und Sie erhalten einen geheimen Link, der gleich in die Zwischenablage kopiert wird („Link kopieren“). Herunterladen geht danach weiterhin.
     Jeder mit diesem Link kann das Video ohne Anmeldung ansehen und herunterladen. Suchmaschinen sollen ihn nicht aufnehmen.
     Unter „Geteilte Videos“ in der Seitenleiste sehen Sie die geteilten Videos. „Löschen“ entfernt ein Video vom Server, der Link wird sofort ungültig. Die Liste zeigt nur die Videos, die in diesem Browser geteilt wurden; die Links selbst funktionieren überall.
     Haben Sie schon heruntergeladen, liegt das Video nicht mehr auf dem Server: dann neu exportieren und zuerst „Link zum Teilen“ wählen.''')),
    ('How do I share an exported video via a link?',
     ['share', 'link', 'share link', 'send', 'publish link', 'shared videos', 'delete link', 'public link'],
     tx('''After exporting, click “🔗 Share link” in the dialog, before downloading. The video then stays on the server permanently and you get an unguessable link that is copied to the clipboard right away (“Copy link”). Downloading still works afterwards.
     Anyone with this link can watch and download the video without signing in. Search engines are asked not to index it.
     Under “Shared videos” in the sidebar you see the shared videos. “Delete” removes a video from the server and the link stops working immediately. The list only shows the videos shared in this browser; the links themselves work everywhere.
     If you have already downloaded it, the video is no longer on the server: export again and choose “Share link” first.''')))

# ================================================================ Projekte
add('projekte', 'bedienung', HOME, [(PD, '1-680'), ('src/stores/timelineProjects.ts', None), (CFG, '104-110'), (README, '485-497')],
    ('Wie speichere ich mein Projekt und öffne es später wieder?',
     ['projekt', 'projekte', 'speichern', 'öffnen', 'weiterarbeiten', 'später weiter', 'automatisch speichern', 'autosave', 'umbenennen', 'neues projekt', 'projekt löschen', 'bearbeitung sichern'],
     tx('''Klicken Sie oben im Editor auf „Projekt“. Im Dialog geben Sie einen Namen ein und speichern; gespeichert werden Videos (als eigene Kopie), Spuren, Clips, Texte, Formen, eigene Bilder und das Projektformat. Unter „Gespeicherte Projekte“ können Sie ein Projekt öffnen, umbenennen oder löschen; „Neues Projekt“ beginnt leer.
     „Automatisch speichern“: Ein geöffnetes, schon einmal gespeichertes Projekt speichert sich wenige Sekunden nach jeder Änderung selbst. Ein ● am Knopf zeigt ungespeicherte Änderungen. Ein neues Projekt müssen Sie zuerst einmal unter einem Namen speichern.
     Ohne Speichern geht die Bearbeitung beim Neuladen oder Schließen der Seite verloren; der Browser fragt vorher nach. Nach dem Öffnen beginnt der Rückgängig-Verlauf neu. Ein Projekt fasst höchstens 50 Videos und 200 Bilder.
     Projekte gehören zu dem Browser, in dem sie angelegt wurden: In einem anderen Browser, auf einem anderen Gerät oder nach dem Löschen der Website-Daten (Cookies) erscheinen sie nicht mehr in der Liste.''')),
    ('How do I save my project and open it again later?',
     ['project', 'projects', 'save', 'open', 'continue later', 'resume', 'save automatically', 'autosave', 'rename', 'new project', 'delete project', 'keep my work'],
     tx('''Click “Project” at the top of the editor. In the dialog you enter a name and save; videos (as their own copy), tracks, clips, texts, shapes, your own images and the project format are saved. Under “Saved projects” you can open, rename or delete a project; “New project” starts empty.
     “Save automatically”: an opened project that has been saved once saves itself a few seconds after each change. A ● on the button shows unsaved changes. A new project must first be saved once under a name.
     Without saving, your work is lost when reloading or closing the page; the browser asks first. After opening, the undo history starts again. A project holds at most 50 videos and 200 images.
     Projects belong to the browser in which they were created: in another browser, on another device or after deleting the website data (cookies) they no longer appear in the list.''')))

add('vollbild', 'bedienung', HOME, [('src/App.vue', '14-55'), ('src/composables/useFullscreen.ts', None)],
    ('Kann ich den Editor im Vollbild nutzen?',
     ['vollbild', 'fullscreen', 'großer bildschirm', 'mehr platz', 'vollbild beenden', 'esc'],
     tx('''Ja. Oben rechts in der Kopfzeile steht „⛶ Vollbild“. Der ganze Editor mit Kopfzeile, Vorschau und Timeline füllt dann den Bildschirm, und Sie arbeiten normal weiter. „Vollbild beenden“ oder die Taste Esc kehrt zurück.
     Der Knopf erscheint nur, wenn der Browser Vollbild unterstützt.''')),
    ('Can I use the editor in full screen?',
     ['full screen', 'fullscreen', 'big screen', 'more space', 'exit full screen', 'esc'],
     tx('''Yes. At the top right of the header there is “⛶ Full screen”. The whole editor with header, preview and timeline then fills the screen and you keep working as usual. “Exit full screen” or the Esc key returns.
     The button only appears if the browser supports full screen.''')))

# ================================================================ KI
add('ki-ueberblick', 'faq', HOME, [(AI, '1-713'), (CFG, '146-190'), ('server/src/lib/claude.ts', None)],
    ('Welche KI-Funktionen hat der Video-Cutter?',
     ['ki', 'künstliche intelligenz', 'ki-funktionen', 'ki-assistent', 'ai', 'automatisch', 'untertitel', 'schnittvorschläge', 'highlights', 'zwischenbilder', 'ki-bild', 'ki-video', 'ki-sprecher'],
     tx('''Im Bereich „KI-Assistent“ der Seitenleiste und in der Medienliste gibt es diese KI-Funktionen:
     - Untertitel erzeugen und „Texte übersetzen“
     - Schnittvorschläge: Füllwörter, Versprecher, Wiederholungen und Pausen finden; „Stille finden“ arbeitet ohne KI
     - Highlights als kurzer Clip (für Reels, TikTok, Shorts)
     - Zwischenbilder (B-Roll): passende Bilder oder kurze Videos zum Gesagten
     - Titel, Beschreibung und Kapitel, z. B. für YouTube
     - KI-Bild und KI-Video für Bild-Clips, mit einer Galerie der erzeugten Dateien
     - KI-Sprecher: Text mit einer KI-Stimme vertonen
     Die Spracherkennung läuft auf dem Server von KodiniTools. Für Texte, Bilder, Videos und Stimmen nutzt der Video-Cutter externe KI-Dienste (Anthropic, Google, ElevenLabs). Was dabei übertragen wird, steht unter „Datenschutz bei den KI-Funktionen“.''')),
    ('Which AI features does the Video Cutter have?',
     ['ai', 'artificial intelligence', 'ai features', 'ai assistant', 'automatic', 'subtitles', 'cut suggestions', 'highlights', 'cutaways', 'ai image', 'ai video', 'ai voice-over'],
     tx('''In the “AI assistant” section of the sidebar and in the media list there are these AI features:
     - Create subtitles and “Translate texts”
     - Cut suggestions: find fillers, slips, repeats and pauses; “Find silence” works without AI
     - Highlights as a short clip (for Reels, TikTok, Shorts)
     - Cutaways (B-roll): matching pictures or short videos for what is said
     - Title, description and chapters, e.g. for YouTube
     - AI image and AI video for image clips, with a gallery of the generated files
     - AI voice-over: speak a text with an AI voice
     Speech recognition runs on the KodiniTools server. For texts, images, videos and voices the Video Cutter uses external AI services (Anthropic, Google, ElevenLabs). What is transferred is described under “Privacy of the AI features”.''')))

add('untertitel', 'bedienung', HOME, [(AI, '230-300'), ('src/timeline/subtitles.ts', None), ('src/lib/aiApi.ts', '20-45'), (AIR, '160-215')],
    ('Wie erzeuge ich Untertitel automatisch?',
     ['untertitel', 'automatische untertitel', 'subtitles', 'transkript', 'transkribieren', 'spracherkennung', 'captions', 'text aus sprache', 'sprache erkennen', 'untertitel übersetzen'],
     tx('''1. Klicken Sie auf der Timeline genau einen Clip mit Ton an (ein Video oder einen Ton-Clip).
     2. Im „KI-Assistent“ unter „Sprache im Video“ die Sprache wählen oder „Automatisch erkennen“ lassen. Wird die falsche Sprache erkannt (z. B. Serbisch statt Kroatisch), die Sprache fest auswählen.
     3. Unter „Sprache der Untertitel“ „Wie gesprochen“, „Deutsch (übersetzen)“ oder „Englisch (übersetzen)“ wählen.
     4. „Untertitel erzeugen“ klicken. Die Spracherkennung dauert je nach Länge einige Minuten.
     Die Untertitel landen als einzelne Text-Clips auf einer Ebene, passend zu Lage, Schnitt und Tempo des Clips, und lassen sich einzeln bearbeiten; das Aussehen aller ändern Sie am besten über den Text-Standard. Alles ist ein Rückgängig-Schritt. Tipp: erst schneiden, dann Untertitel erzeugen. Liegt die Sprache auf einer anderen Spur, markieren Sie dort den Ton-Clip.''')),
    ('How do I create subtitles automatically?',
     ['subtitles', 'automatic subtitles', 'captions', 'transcript', 'transcribe', 'speech recognition', 'speech to text', 'recognise speech', 'translate subtitles'],
     tx('''1. On the timeline, click exactly one clip with sound (a video or an audio clip).
     2. In the “AI assistant”, choose the language under “Language in the video” or let it “Detect automatically”. If the wrong language is detected (e.g. Serbian instead of Croatian), select the language explicitly.
     3. Under “Subtitle language” choose “As spoken”, “German (translate)” or “English (translate)”.
     4. Click “Create subtitles”. Speech recognition takes a few minutes depending on the length.
     The subtitles land as single text clips on a layer, matching the clip’s position, cuts and speed, and can be edited one by one; the look of all of them is best changed via the text default. Everything is one undo step. Tip: cut first, then create subtitles. If the speech is on another track, select the audio clip there.''')))

add('texte-uebersetzen', 'bedienung', HOME, [(AI, '300-330'), (AIR, '418-455')],
    ('Wie übersetze ich die Texte im Video?',
     ['übersetzen', 'übersetzung', 'texte übersetzen', 'translate', 'englisch', 'deutsch', 'sprache ändern', 'untertitel übersetzen'],
     tx('''Im „KI-Assistent“ ersetzt „Texte übersetzen“ alle Texte auf nicht gesperrten Spuren durch die Übersetzung, auch von Hand eingefügte. Zeit, Position und Design bleiben gleich. Wählen Sie dazu die Zielsprache (Deutsch oder Englisch).
     Mit Rückgängig holen Sie die alten Texte zurück. Bleiben einzelne Texte unverändert, meldet der Video-Cutter das („… Texte übersetzt, … unverändert“). Texte, die nicht übersetzt werden sollen, legen Sie vorher auf eine gesperrte Spur.''')),
    ('How do I translate the texts in the video?',
     ['translate', 'translation', 'translate texts', 'english', 'german', 'change language', 'translate subtitles'],
     tx('''In the “AI assistant”, “Translate texts” replaces all texts on unlocked tracks with their translation, including texts added by hand. Time, position and design stay the same. Choose the target language (German or English) for this.
     Undo brings back the old texts. If some texts remain unchanged, the Video Cutter says so (“… texts translated, … unchanged”). Put texts that should not be translated on a locked track beforehand.''')))

add('schnittvorschlaege', 'bedienung', HOME, [(AI, '130-230'), (AI, '286-420'), ('src/timeline/silence.ts', None), ('src/timeline/cutSuggestions.ts', None)],
    ('Wie entferne ich Füllwörter, Versprecher und Pausen automatisch?',
     ['schnittvorschläge', 'füllwörter', 'ähm', 'äh', 'versprecher', 'wiederholungen', 'pausen', 'stille', 'stille finden', 'stille entfernen', 'pausen entfernen', 'jump cut', 'herausschneiden'],
     tx('''Markieren Sie den Clip mit Sprache. Im „KI-Assistent“ gibt es zwei Wege:
     - „Vorschläge erstellen“ (Schnittvorschläge, mit KI): findet Füllwörter, Versprecher, Wiederholungen und Pausen ab der unter „Pausen ab“ eingestellten Länge (Voreinstellung 1,2 s).
     - „Stille finden“ (ohne KI): sucht Pausen in der Wellenform; unter „Was als Stille gilt“ wählen Sie „nur ganz leise“, „normal“ oder „auch Rauschen“. Ein kurzer Rest bleibt vor und nach dem Gesprochenen stehen.
     Die Stellen erscheinen als Liste und rot markiert auf dem Clip. Ein Klick springt hin; Häkchen bestimmen, was herausfliegt. Zum Probehören spielt der Player kurz davor, überspringt die Stelle und hält kurz danach an.
     „Herausschneiden und Lücken schließen“ entfernt alle angehakten Bereiche samt Ton und rückt alles Spätere nach, in einem Rückgängig-Schritt.''')),
    ('How do I remove filler words, slips and pauses automatically?',
     ['cut suggestions', 'filler words', 'um', 'uh', 'slips', 'repeats', 'pauses', 'silence', 'find silence', 'remove silence', 'remove pauses', 'jump cut', 'cut out'],
     tx('''Select the clip with speech. The “AI assistant” offers two ways:
     - “Get suggestions” (cut suggestions, with AI): finds fillers, slips, repeats and pauses from the length set under “Pauses from” (default 1.2 s).
     - “Find silence” (without AI): looks for pauses in the waveform; under “What counts as silence” choose “only very quiet”, “normal” or “noise too”. A short rest stays before and after the speech.
     The spots appear as a list and marked red on the clip. A click jumps there; check marks decide what is cut out. To listen, the player starts shortly before, skips the spot and stops shortly after.
     “Cut out and close gaps” removes all checked ranges including the sound and moves everything later up, in one undo step.''')))

add('highlights', 'bedienung', HOME, [('src/components/timeline/HighlightsPanel.vue', '1-409'), ('src/lib/aiApi.ts', '150-160')],
    ('Wie mache ich aus einem langen Video einen kurzen Clip für Reels, TikTok oder Shorts?',
     ['highlights', 'kurzer clip', 'short', 'shorts', 'reels', 'tiktok', 'beste stellen', 'zusammenschnitt', 'hochformat', 'social media', 'kurzvideo'],
     tx('''Markieren Sie einen Video-Clip mit Sprache und öffnen Sie im „KI-Assistent“ „Highlights als kurzer Clip“.
     1. „Ziel-Länge (s)“ einstellen (15 bis 90 Sekunden, Voreinstellung 45; empfohlen 30 bis 60).
     2. „Beste Stellen finden“: Die KI wählt aus dem Gesprochenen passende Stellen mit Bewertung von 1 bis 10. Sie sind grün auf dem Clip markiert und alle angehakt.
     3. Stellen ansehen („▶ Alle angehakten hintereinander ansehen“), Häkchen anpassen.
     4. „Format“ wählen: Hochformat 9:16, Quadrat 1:1, Hochformat 4:5 oder „Format beibehalten“.
     5. „Als kurzen Clip übernehmen“: Die Timeline wird durch die Stellen ersetzt, mittig zugeschnitten. Texte, andere Spuren und Marker fallen weg.
     Rückgängig holt die alte Timeline zurück. Ein geöffnetes Projekt bleibt unverändert; speichern Sie den kurzen Clip als neues Projekt.''')),
    ('How do I turn a long video into a short clip for Reels, TikTok or Shorts?',
     ['highlights', 'short clip', 'short', 'shorts', 'reels', 'tiktok', 'best moments', 'highlight reel', 'portrait', 'social media', 'short video'],
     tx('''Select a video clip with speech and open “Highlights as a short clip” in the “AI assistant”.
     1. Set the “Target length (s)” (15 to 90 seconds, default 45; 30 to 60 recommended).
     2. “Find best moments”: the AI picks suitable moments from the speech with a rating from 1 to 10. They are marked green on the clip and all checked.
     3. Watch the moments (“▶ Watch all checked one after another”) and adjust the check marks.
     4. Choose the “Format”: portrait 9:16, square 1:1, portrait 4:5 or “Keep format”.
     5. “Create short clip”: the timeline is replaced by the moments, cropped to the centre. Texts, other tracks and markers are dropped.
     Undo brings back the old timeline. An opened project stays unchanged; save the short clip as a new project.''')))

add('zwischenbilder', 'bedienung', HOME, [('src/components/timeline/BrollPanel.vue', '1-499'), ('src/lib/aiApi.ts', '230-240'), ('src/timeline/broll.ts', None)],
    ('Was sind Zwischenbilder (B-Roll) und wie füge ich sie ein?',
     ['zwischenbilder', 'b-roll', 'broll', 'schnittbilder', 'bilder zum gesagten', 'ki-bilder einfügen', 'illustrieren', 'bebildern'],
     tx('''Zwischenbilder zeigen zum Gesagten ein passendes Bild oder kurzes Video, während der Ton weiterläuft.
     1. Im „KI-Assistent“ „Zwischenbilder (B-Roll)“ öffnen, „Art der Zwischenbilder“ (die KI entscheidet, nur Bilder, nur Videos), Stil und „Höchstens so viele Stellen“ (1 bis 12, Voreinstellung 5) wählen.
     2. „Stellen vorschlagen“: Die KI liest das Gesprochene der ganzen Timeline und schlägt Stellen mit Art und Prompt vor. Beides können Sie ändern.
     3. „Angehakte erzeugen“ (oder „Nur diese erzeugen“): Die Bilder bzw. Videos entstehen per KI. Videos dauern je Stück mehrere Minuten.
     4. „Fertige einfügen“: Jedes Zwischenbild kommt an seine Stelle auf eine Video-Spur über dem Video, ohne Ton und mit weicher Blende.
     Die erzeugten Dateien liegen auch in der Galerie und in der Medienliste. Alles lässt sich rückgängig machen.''')),
    ('What are cutaways (B-roll) and how do I add them?',
     ['cutaways', 'b-roll', 'broll', 'cutaway shots', 'pictures for what is said', 'insert ai images', 'illustrate'],
     tx('''Cutaways show a matching picture or short video for what is being said, while the sound keeps running.
     1. In the “AI assistant”, open “Cutaways (B-roll)”, choose the “Type of cutaways” (the AI decides, pictures only, videos only), the style and “At most this many moments” (1 to 12, default 5).
     2. “Suggest moments”: the AI reads the speech of the whole timeline and suggests moments with type and prompt. You can change both.
     3. “Create checked” (or “Create only this one”): the pictures or videos are generated by AI. Videos take several minutes each.
     4. “Insert finished”: each cutaway goes to its spot on a video track above the video, without sound and with a soft fade.
     The generated files are also in the gallery and the media list. Everything can be undone.''')))

add('titel-beschreibung', 'bedienung', HOME, [('src/components/timeline/PublishPanel.vue', '1-445'), ('src/timeline/publish.ts', '20-30')],
    ('Wie lasse ich Titel, Beschreibung, Hashtags und Kapitel für YouTube erstellen?',
     ['titel', 'beschreibung', 'hashtags', 'kapitel', 'youtube', 'videobeschreibung', 'titelvorschläge', 'seo', 'veröffentlichen', 'kapitel automatisch'],
     tx('''Im „KI-Assistent“ unter „Titel, Beschreibung und Kapitel“:
     1. „Sprache der Texte“ wählen und „Titel und Beschreibung erzeugen“ klicken. Die KI liest das Gesprochene der ganzen Timeline (Ton der Videos, ohne Musik).
     2. Sie erhalten Titelvorschläge (höchstens 100 Zeichen), eine Beschreibung, Hashtags und Kapitel. Alles ist bearbeitbar.
     3. „Kopieren“ bei einzelnen Teilen oder „Alles für die Videobeschreibung kopieren“ (Beschreibung, angehakte Kapitel als „0:00 Name“ und Hashtags).
     4. „Als Marker übernehmen“ setzt je Kapitel einen Marker; beim Export kommen sie als Kapitel in die Datei.
     Grenzen: höchstens 10 verschiedene Videos auf der Timeline; ohne hörbaren Ton gibt es nichts auszuwerten. YouTube zeigt Kapitel erst ab drei Stück, beginnend bei 0:00.''')),
    ('How do I get a title, description, hashtags and chapters for YouTube?',
     ['title', 'description', 'hashtags', 'chapters', 'youtube', 'video description', 'title suggestions', 'seo', 'publish', 'automatic chapters'],
     tx('''In the “AI assistant” under the title, description and chapters section:
     1. Choose the “Language of the texts” and click “Create title and description”. The AI reads the speech of the whole timeline (sound of the videos, without music).
     2. You get title suggestions (at most 100 characters), a description, hashtags and chapters. Everything can be edited.
     3. “Copy” single parts or “Copy everything for the video description” (description, checked chapters as “0:00 Name” and hashtags).
     4. “Add as markers” sets a marker per chapter; on export they go into the file as chapters.
     Limits: at most 10 different videos on the timeline; without audible sound there is nothing to analyse. YouTube only shows chapters from three on, starting at 0:00.''')))

add('ki-bild-video', 'bedienung', HOME, [('src/components/StillAiImage.vue', '1-734'), ('src/lib/aiApi.ts', '280-285'), ('src/lib/aiApi.ts', '440-445'), ('src/components/StillGallery.vue', None)],
    ('Wie erzeuge ich ein Bild oder ein kurzes Video mit KI?',
     ['ki-bild', 'ki-video', 'bild erzeugen', 'video erzeugen', 'bild generieren', 'video generieren', 'prompt', 'varianten', 'galerie', 'stil', 'hintergrund erzeugen'],
     tx('''In der Medienliste „+ Bild-Clip / KI-Bild / KI-Video“ öffnen und „✨ Bild oder Video mit KI erzeugen …“ klicken.
     Bild: „Idee / Stichworte“ und „Stil“ angeben (z. B. Foto, Illustration, Minimal, Farbverlauf, Kino-Look, 3D), „Varianten“ (1 bis 4) wählen. „✍ Prompt von Claude schreiben lassen“ formuliert den Prompt, auf Wunsch mit Standbild und Transkript der Nachbarclips. „🎨 Bilder erzeugen“ erstellt die Varianten; eine davon wird zum Hintergrundbild des Bild-Clips, ⬇ speichert sie als Datei. Texte nicht ins Bild malen lassen, sondern danach mit „+ Text“ einblenden.
     Video: unter „Was soll erzeugt werden?“ „🎬 Video“ und die „Länge“ (4, 6, 8, 10 oder 15 Sekunden) wählen und „🎬 Video erzeugen und einfügen“. Das dauert meist 1 bis 3 Minuten; der Clip mit Ton kommt in die Medienliste.
     Alle erzeugten Bilder und Videos landen in der „Galerie“, wo man sie wiederverwenden, herunterladen oder löschen kann. Die Galerie zeigt nur, was in diesem Browser erzeugt wurde.''')),
    ('How do I generate an image or a short video with AI?',
     ['ai image', 'ai video', 'generate image', 'generate video', 'create image', 'create video', 'prompt', 'variants', 'gallery', 'style', 'generate background', 'how long can an ai video be', 'ai video length'],
     tx('''In the media list open “+ Image clip / AI image / AI video” and click “✨ Generate image or video with AI …”.
     Image: enter “Idea / keywords” and the “Style” (e.g. photo, illustration, minimal, gradient, cinematic, 3D) and choose “Variants” (1 to 4). “✍ Let Claude write the prompt” writes the prompt, optionally with still frame and transcript of the neighbouring clips. “🎨 Generate images” creates the variants; one becomes the background image of the image clip, ⬇ saves it as a file. Do not have text painted into the image; add it afterwards with “+ Text”.
     Video: under “What should be generated?” choose “🎬 Video” and the “Length” (4, 6, 8, 10 or 15 seconds), then “🎬 Generate video and insert”. This usually takes 1 to 3 minutes; the clip with sound goes into the media list.
     All generated images and videos land in the “Gallery”, where they can be reused, downloaded or deleted. The gallery only shows what was generated in this browser.''')))

add('ki-sprecher', 'bedienung', HOME, [('src/components/timeline/VoiceOverForm.vue', '1-612'), ('src/lib/aiApi.ts', '600-615'), ('server/src/lib/elevenlabs.ts', None)],
    ('Wie lasse ich einen Text von einer KI-Stimme sprechen?',
     ['ki-sprecher', 'ki-stimme', 'sprecher', 'text zu sprache', 'vorlesen', 'vertonen', 'stimme', 'sprechertext', 'voice-over', 'computerstimme', 'tts'],
     tx('''In der Medienliste „🗣 KI-Sprecher“ öffnen:
     1. „Sprache“ wählen und den „Sprechertext“ eingeben. Alternativ „Text von Claude schreiben lassen“: Thema unter „Worum soll es gehen?“ und „Ungefähre Länge (s)“ (5 bis 300) angeben, dann „Text schreiben“. „In … übersetzen“ übersetzt den Text, „Vorherigen Text zurückholen“ macht das rückgängig.
     2. „Stimme“ wählen und mit „Hörprobe der Stimme“ anhören.
     3. „Sprechtempo“ (0,7 bis 1,2) und „Stabilität (%)“ einstellen: niedrig klingt lebendiger, hoch gleichmäßiger.
     4. „Vertonen und einfügen“: Die Aufnahme kommt in die Medienliste und am Abspielkopf auf eine Ton-Spur.
     Die Stimme erkennt die Sprache am Text.''')),
    ('How do I have a text spoken by an AI voice?',
     ['ai voice-over', 'ai voice', 'narrator', 'text to speech', 'read aloud', 'voice-over', 'voice', 'script', 'computer voice', 'tts'],
     tx('''In the media list open “🗣 AI voice-over”:
     1. Choose the “Language” and enter the “Script”. Alternatively “Let Claude write the text”: give the topic under “What should it be about?” and the “Approximate length (s)” (5 to 300), then “Write text”. “Translate into …” translates the text, “Restore previous text” undoes that.
     2. Choose a “Voice” and listen with “Voice sample”.
     3. Set the “Speaking rate” (0.7 to 1.2) and “Stability (%)”: low sounds livelier, high more even.
     4. “Generate and insert”: the recording goes into the media list and onto an audio track at the playhead.
     The voice detects the language from the text.''')))

# ================================================================ Technik / Datenschutz
add('verarbeitung', 'technik', HOME, [(README, '1-12'), (MEDIA, '100-145'), ('src/preview/player.ts', '1-50'), ('src/lib/voiceRecording.ts', None)],
    ('Wird mein Video hochgeladen? Wo wird es bearbeitet?',
     ['hochgeladen', 'upload', 'server', 'browser', 'lokal', 'datenschutz', 'privat', 'wo verarbeitet', 'verarbeitung', 'sicher', 'dateien'],
     tx('''Ja. Beim Video-Cutter läuft die Bearbeitung auf dem Server von KodiniTools, nicht im Browser. Alle Videos, Tondateien und Bilder, die Sie in die Medienliste laden, werden hochgeladen. Auch Sprachaufnahmen, eigene Bilder und Grafiken gehen für Vorschau und Export als Datei an den Server.
     Auf dem Server entstehen daraus eine Vorschau-Kopie, Wellenform und Filmstreifen, die Vorschau-Abschnitte und schließlich die Exportdatei. Der Browser zeigt nur an und schickt die Bearbeitungsschritte.
     Im Browser bleiben nur Einstellungen wie Sprache, Theme, der Text-Standard und einige Ansichtsoptionen.
     Für die KI-Funktionen gehen zusätzlich Daten an externe Dienste; siehe „Datenschutz bei den KI-Funktionen“. Wie lange Dateien auf dem Server bleiben, steht unter „Wie lange bleiben meine Dateien auf dem Server?“.''')),
    ('Is my video uploaded? Where is it edited?',
     ['uploaded', 'upload', 'server', 'browser', 'local', 'privacy', 'private', 'where processed', 'processing', 'secure', 'files'],
     tx('''Yes. In the Video Cutter, editing runs on the KodiniTools server, not in the browser. All videos, audio files and images you load into the media list are uploaded. Voice recordings, your own images and graphics are also sent to the server as files for preview and export.
     On the server, a preview copy, waveform and filmstrip, the preview segments and finally the export file are created from them. The browser only displays and sends the editing steps.
     Only settings such as language, theme, the text default and some view options stay in the browser.
     For the AI features, data also goes to external services; see “Privacy of the AI features”. How long files stay on the server is described under “How long do my files stay on the server?”.''')))

add('loeschfristen', 'technik', HOME, [(CFG, '55-140'), ('server/src/routes/cut.ts', '555-575'), ('server/src/lib/jobs.ts', '160-210'), ('src/i18n.ts', '735-736')],
    ('Wie lange bleiben meine Dateien beim Video-Cutter auf dem Server?',
     ['löschen', 'gelöscht', 'löschfrist', 'aufbewahrung', 'wie lange', 'speicherdauer', 'automatisch gelöscht', 'nach download', '2 stunden', 'dauerhaft'],
     tx('''Laut Programmcode gelten diese Fristen:
     - Hochgeladene Medien (Videos, Ton, Bilder, Bild-Clips, KI-Videos in der Medienliste): werden gelöscht, wenn sie etwa 2 Stunden nicht benutzt wurden, oder sofort mit „Entfernen“. Dabei verschwinden auch Vorschau-Kopie, Wellenform und Filmstreifen.
     - Exportierte Datei: wird beim Herunterladen gelöscht, sonst nach etwa 30 Minuten.
     - Projekte (mit eigenen Videokopien), Galerie der KI-Bilder und -Videos, Ton-Ordner (MP3) und geteilte Videos: bleiben dauerhaft, bis sie gelöscht werden. Sie sind nur in dem Browser sichtbar, in dem sie angelegt wurden.
     Wer an einem Video länger arbeiten will, speichert es deshalb als Projekt. Die Fristen sind auf dem Server einstellbar; die Werte oben beschreiben den Stand des Programmcodes.''')),
    ('How long do my files stay on the server with the Video Cutter?',
     ['delete', 'deleted', 'retention', 'how long', 'storage period', 'automatically deleted', 'after download', '2 hours', 'permanently'],
     tx('''According to the program code, these periods apply:
     - Uploaded media (videos, audio, images, image clips, AI videos in the media list): deleted when not used for about 2 hours, or immediately with “Remove”. Preview copy, waveform and filmstrip go with them.
     - Exported file: deleted on download, otherwise after about 30 minutes.
     - Projects (with their own video copies), the gallery of AI images and videos, the audio folder and shared videos: stay until they are deleted. They are only visible in the browser in which they were created.
     So if you want to work on a video for longer, save it as a project. The periods can be configured on the server; the values above describe the state of the program code.''')))

add('ki-datenschutz', 'technik', HOME, [('server/src/lib/claude.ts', '640-760'), ('server/src/lib/gemini.ts', '170-210'), ('server/src/lib/elevenlabs.ts', '200-240'), ('server/src/lib/whisper.ts', None), (README, None)],
    ('Datenschutz bei den KI-Funktionen: Welche Daten gehen an welchen Dienst?',
     ['ki datenschutz', 'datenschutz ki', 'anthropic', 'claude', 'google', 'elevenlabs', 'whisper', 'drittanbieter', 'externe dienste', 'daten übertragen', 'transkript', 'usa'],
     tx('''Laut Programmcode:
     - Spracherkennung („Sprache erkennen“, Untertitel, Schnittvorschläge): läuft auf dem Server von KodiniTools; der Ton geht dafür nicht an einen externen Dienst.
     - Claude von Anthropic: bekommt die erkannten Texte (Transkript) für Untertitel, Übersetzung, Schnittvorschläge, Highlights, Zwischenbilder sowie Titel und Beschreibung, außerdem Ihre Stichworte für Prompts und Sprechertexte. Bei „Nachbarclips einbeziehen“ gehen zusätzlich Standbilder aus Ihren Videos an Claude.
     - Google: bekommt die Prompts für KI-Bilder, KI-Videos und Zwischenbilder.
     - ElevenLabs: bekommt den Sprechertext für den KI-Sprecher.
     Ihre Videodateien selbst werden nicht an diese Dienste geschickt. Die KI-Funktionen laufen nur, wenn Sie sie starten. Wenn Sie keine Daten an externe Dienste geben wollen, nutzen Sie sie nicht; „Stille finden“ und „Takt erkennen“ kommen ohne KI aus.''')),
    ('Privacy of the AI features: which data goes to which service?',
     ['ai privacy', 'privacy ai', 'anthropic', 'claude', 'google', 'elevenlabs', 'whisper', 'third party', 'external services', 'data transfer', 'transcript', 'usa'],
     tx('''According to the program code:
     - Speech recognition (“Recognise speech”, subtitles, cut suggestions): runs on the KodiniTools server; the sound is not sent to an external service for it.
     - Claude by Anthropic: receives the recognised texts (transcript) for subtitles, translation, cut suggestions, highlights, cutaways and title and description, plus your keywords for prompts and scripts. With “Include neighbouring clips”, still frames from your videos are also sent to Claude.
     - Google: receives the prompts for AI images, AI videos and cutaways.
     - ElevenLabs: receives the script for the AI voice-over.
     Your video files themselves are not sent to these services. The AI features only run when you start them. If you do not want to share data with external services, do not use them; “Find silence” and “Detect beat” work without AI.''')))

add('grenzen', 'technik', HOME, [(CFG, '36-140'), ('server/src/lib/render/doc.ts', '353-362'), ('nginx', None) if False else (CFG, '146-150'), ('src/stores/timeline.ts', '85-100')],
    ('Wie groß und wie lang darf ein Video im Video-Cutter sein?',
     ['grenzen', 'limit', 'maximale größe', 'dateigröße', 'wie groß', 'wie lang', 'maximal', 'gb', 'stunden', 'zu groß', 'begrenzung', 'spuren', 'clips', 'timeline länge', 'wie lang darf', 'maximale länge', 'timeline'],
     tx('''Laut Programmcode gelten diese Grenzen:
     - Datei beim Hochladen: höchstens 2 GB (Videos und Ton); Bilder höchstens 30 MB und 12.000 Pixel Kantenlänge.
     - Timeline und Export: höchstens 4 Stunden.
     - Projekt: höchstens 16 Spuren und 500 Clips; ein Projekt fasst beim Speichern höchstens 50 Videos und 200 Bilder.
     - Projektformat: höchstens 3840 Pixel je Seite und 60 Bilder/s.
     - Bild-Clips: 0,5 bis 600 Sekunden; Sprachaufnahmen bis 10 Minuten.
     - Server: nur wenige Exporte laufen gleichzeitig; ist er ausgelastet, kommt „Server ausgelastet. Bitte gleich erneut versuchen.“ Zu viele Anfragen in kurzer Zeit werden ebenfalls kurz gebremst.
     Diese Werte sind auf dem Server einstellbar; maßgeblich ist der aktuelle Server.''')),
    ('How large and how long may a video be in the Video Cutter?',
     ['limits', 'limit', 'maximum size', 'file size', 'how large', 'how long', 'maximum', 'gb', 'hours', 'too large', 'restriction', 'tracks', 'clips', 'timeline length', 'maximum length', 'timeline'],
     tx('''According to the program code, these limits apply:
     - File upload: at most 2 GB (videos and audio); images at most 30 MB and 12,000 pixels per side.
     - Timeline and export: at most 4 hours.
     - Project: at most 16 tracks and 500 clips; a saved project holds at most 50 videos and 200 images.
     - Project format: at most 3840 pixels per side and 60 frames/s.
     - Image clips: 0.5 to 600 seconds; voice recordings up to 10 minutes.
     - Server: only a few exports run at the same time; if it is busy, a message says the server is busy and to try again shortly. Too many requests in a short time are also briefly slowed down.
     These values can be configured on the server; the current server is what counts.''')))

add('ausgabeformat', 'technik', HOME, [(EX, '60-100'), ('server/src/routes/render.ts', '100-120'), (README, '248-256')],
    ('In welchem Format speichert der Video-Cutter das Video?',
     ['ausgabeformat', 'exportformat', 'mp4', 'h.264', 'h264', 'aac', 'mov', 'webm', 'gif', 'format export', 'codec', 'crf', 'dateigröße'],
     tx('''Der Export ist eine MP4-Datei mit H.264-Video und AAC-Ton, in der Größe und Bildrate des Projektformats. Die Qualitätsstufen „Hoch“, „Standard“ und „Klein“ unterscheiden sich in Bildqualität und Dateigröße.
     Nur „Verlustfrei (ohne Neu-Kodieren)“ behält den Container der Quelle, zum Beispiel MOV, WebM oder MKV.
     Andere Formate wie GIF, AVI oder WebM als Ziel bietet der Video-Cutter nicht an. Brauchen Sie ein anderes Format, wandeln Sie das exportierte MP4 mit dem Videokonverter um. Nur den Ton eines Clips speichern Sie über den Ton-Ordner (siehe „Ton-Ordner“).''')),
    ('Which format does the Video Cutter save the video in?',
     ['output format', 'export format', 'mp4', 'h.264', 'h264', 'aac', 'mov', 'webm', 'gif', 'export format', 'codec', 'crf', 'file size'],
     tx('''The export is an MP4 file with H.264 video and AAC audio, at the size and frame rate of the project format. The quality levels “High”, “Standard” and “Small” differ in picture quality and file size.
     Only “Lossless (no re-encoding)” keeps the source container, for example MOV, WebM or MKV.
     The Video Cutter does not offer other target formats such as GIF, AVI or WebM. If you need another format, convert the exported MP4 with the Video Converter. You save just the sound of a clip via the audio folder (see “Audio folder”).''')))

add('geraete-browser', 'technik', HOME, [('src/preview/player.ts', '10-20'), (EX, '100-125'), ('src/components/timeline/VoiceRecorder.vue', None), (VT, None)],
    ('Funktioniert der Video-Cutter auf dem Handy oder Tablet? Welcher Browser?',
     ['handy', 'smartphone', 'iphone', 'ipad', 'android', 'tablet', 'mobil', 'browser', 'chrome', 'firefox', 'safari', 'edge', 'unterstützt', 'vorschau geht nicht'],
     tx('''Der Video-Cutter ist für den Computer mit Maus und großem Bildschirm gebaut; die Timeline braucht Platz und genaues Ziehen.
     Technische Voraussetzung für die Vorschau ist ein Browser, der Videoabschnitte mit H.264 und AAC stückweise abspielen kann (Media Source Extensions), etwa aktuelle Versionen von Chrome, Edge oder Firefox am Computer. Auf dem iPhone nutzt der Video-Cutter laut Programmcode die dort vorhandene Variante dieser Schnittstelle (ab iOS 17.1). Fehlt beides, erscheint „Die Vorschau ist auf diesem Gerät nicht verfügbar. Schneiden und Exportieren funktionieren trotzdem.“
     Weitere Unterschiede: Der „Speichern unter“-Dialog beim Herunterladen erscheint nur in Chrome und Edge; andere Browser laden direkt herunter. Sprachaufnahmen brauchen Mikrofon-Zugriff im Browser.''')),
    ('Does the Video Cutter work on a phone or tablet? Which browser?',
     ['phone', 'smartphone', 'iphone', 'ipad', 'android', 'tablet', 'mobile', 'browser', 'chrome', 'firefox', 'safari', 'edge', 'supported', 'preview not working'],
     tx('''The Video Cutter is built for a computer with mouse and large screen; the timeline needs space and precise dragging.
     The technical requirement for the preview is a browser that can play video segments with H.264 and AAC piece by piece (Media Source Extensions), such as current versions of Chrome, Edge or Firefox on a computer. On the iPhone the Video Cutter uses, according to the program code, the variant of this interface available there (from iOS 17.1). If both are missing, “The preview is not available on this device. Cutting and exporting still work.” appears.
     Other differences: the “Save as” dialog when downloading only appears in Chrome and Edge; other browsers download directly. Voice recordings need microphone access in the browser.''')))

add('einstellungen-sprache', 'technik', HOME, [('src/stores/settings.ts', '110-230'), ('src/stores/textDefault.ts', None), ('src/stores/timelineProjects.ts', '55-70')],
    ('Merkt sich der Video-Cutter meine Einstellungen? Wie stelle ich Sprache und Design um?',
     ['einstellungen', 'merken', 'sprache', 'englisch', 'deutsch', 'dunkel', 'hell', 'dark mode', 'theme', 'design', 'einstellungen behalten'],
     tx('''Sprache (Deutsch/Englisch) und helles oder dunkles Design stellen Sie in der Navigation oben auf der Seite um; die englische Fassung erreichen Sie auch über kodinitools.com/video-cutter/?lang=en.
     Im Browser gemerkt werden: Sprache, Design, der Text-Standard, „Automatisch speichern“ für Projekte, die gewählten KI-Modelle und Stimme sowie Ansichtsoptionen der Vorschau (Raster, volle Auflösung, Schrittweite).
     Die Bearbeitung selbst (Timeline mit Clips) wird nicht im Browser gemerkt. Um sie zu behalten, speichern Sie sie als Projekt.''')),
    ('Does the Video Cutter remember my settings? How do I switch language and design?',
     ['settings', 'remember', 'language', 'english', 'german', 'dark', 'light', 'dark mode', 'theme', 'design', 'saved settings'],
     tx('''You switch the language (German/English) and the light or dark design in the navigation at the top of the page; the English version is also at kodinitools.com/video-cutter/?lang=en.
     The browser remembers: language, design, the text default, “Save automatically” for projects, the chosen AI models and voice, and preview view options (grid, full resolution, step size).
     The editing itself (timeline with clips) is not remembered in the browser. To keep it, save it as a project.''')))

# ================================================================ Anleitungen
add('anleitung-kuerzen', 'anleitung', HOME, [(TV, '635-662'), (EX, None)],
    ('Wie kürze ich ein Video schnell (Anfang und Ende abschneiden)?',
     ['video kürzen', 'anfang abschneiden', 'ende abschneiden', 'video trimmen', 'schnell kürzen', 'nur kürzen', 'anleitung', 'schritt für schritt'],
     tx('''So geht es im Editor mit Timeline:
     1. Video in der Medienliste hochladen und mit „+ Timeline“ auf die Timeline legen.
     2. Den linken Rand des Clips nach rechts ziehen, bis der Anfang passt; den rechten Rand nach links für das Ende. Genauer geht es so: Abspielkopf setzen, „Teilen“ (S), das überflüssige Stück markieren und mit „Löschen + Lücke schließen“ (Umschalt+Entf) entfernen.
     3. „Exportieren“, Qualität wählen, „Export starten“ und „Herunterladen“.
     Haben Sie nur gekürzt, ohne Texte oder sonstige Änderungen, und beginnt der Clip am Anfang der Timeline, können Sie „Verlustfrei (ohne Neu-Kodieren)“ wählen. Das geht sehr schnell und behält die Originalqualität.''')),
    ('How do I quickly trim a video (cut off the start and end)?',
     ['trim video', 'cut off start', 'cut off end', 'shorten video', 'quick trim', 'only trim', 'guide', 'step by step'],
     tx('''This is how it works in the timeline editor:
     1. Upload the video in the media list and put it on the timeline with “+ Timeline”.
     2. Drag the clip’s left edge to the right until the start fits; drag the right edge to the left for the end. More precisely: set the playhead, “Split” (S), select the unneeded piece and remove it with “Delete + close gap” (Shift+Del).
     3. “Export”, choose the quality, “Start export” and “Download”.
     If you only trimmed, without texts or other changes, and the clip starts at the beginning of the timeline, you can choose “Lossless (no re-encoding)”. That is very fast and keeps the original quality.''')))

add('anleitung-zusammenfuegen', 'anleitung', HOME, [(MP, None), (CI, None), (OPS, None)],
    ('Wie füge ich mehrere Videos zu einem zusammen?',
     ['zusammenfügen', 'videos verbinden', 'aneinanderhängen', 'mehrere videos', 'zusammenschneiden', 'kombinieren', 'merge', 'verbinden', 'reihenfolge'],
     tx('''1. Alle Videos in der Medienliste hochladen.
     2. Die Videos in der gewünschten Reihenfolge nacheinander mit „+ Timeline“ auf die Timeline legen. Jedes landet am Abspielkopf; setzen Sie ihn vorher ans Ende des vorigen Clips, oder ziehen Sie die Clips danach an die richtige Stelle („Einrasten“ hilft).
     3. Bei Bedarf Übergänge setzen: Clip markieren, im Feld „Clip“ „Übergang am Anfang“ wählen.
     4. „Exportieren“.
     Videos mit anderer Größe werden ins Projektformat eingepasst, das das erste Video festlegt. Unterschiedlich laute Videos gleicht „Lautstärke angleichen“ im Export an.''')),
    ('How do I join several videos into one?',
     ['join', 'combine videos', 'merge videos', 'several videos', 'stitch', 'put together', 'merge', 'connect', 'order'],
     tx('''1. Upload all videos in the media list.
     2. Put the videos on the timeline one after another in the desired order with “+ Timeline”. Each lands at the playhead; move it to the end of the previous clip first, or drag the clips into place afterwards (“Snap” helps).
     3. Add transitions if needed: select a clip and choose “Transition at the start” in the “Clip” panel.
     4. “Export”.
     Videos of a different size are fitted into the project format set by the first video. “Normalize loudness” in the export evens out videos of different loudness.''')))

add('anleitung-hochformat', 'anleitung', HOME, [('src/components/timeline/ProjectSettings.vue', None), (CI, None)],
    ('Wie mache ich aus einem Querformat-Video ein Hochformat-Video (9:16)?',
     ['hochformat', 'querformat zu hochformat', '9:16', 'reels', 'tiktok', 'shorts', 'story', 'vertikal', 'umwandeln hochformat', 'handyformat'],
     tx('''1. Video auf die Timeline legen.
     2. Oben unter „Format“ 1080 × 1920 (9:16, Instagram Reel / TikTok / YouTube Shorts) wählen. Das Video wird eingepasst, oben und unten erscheint der Hintergrund.
     3. Um das Bild zu füllen: Clip markieren, im Feld „Clip“ „✂ Bildausschnitt in der Vorschau wählen“ und den Ausschnitt auf das Wichtige ziehen. Alternativ „Bild-in-Bild“ für ein kleineres Video vor farbigem Hintergrund.
     4. „Exportieren“.
     Für einen kurzen Zusammenschnitt aus einem langen Gespräch gibt es außerdem „Highlights als kurzer Clip“ im KI-Assistent; dort lässt sich das Format 9:16 direkt wählen.''')),
    ('How do I turn a landscape video into a portrait video (9:16)?',
     ['portrait', 'landscape to portrait', '9:16', 'reels', 'tiktok', 'shorts', 'story', 'vertical', 'convert to portrait', 'phone format'],
     tx('''1. Put the video on the timeline.
     2. At the top under “Format”, choose 1080 × 1920 (9:16, Instagram Reel / TikTok / YouTube Shorts). The video is fitted in, with the background showing above and below.
     3. To fill the picture: select the clip, use “✂ Choose crop in the preview” in the “Clip” panel and drag the crop onto what matters. Alternatively use “Picture-in-picture” for a smaller video in front of a coloured background.
     4. “Export”.
     For a short cut from a long talk there is also “Highlights as a short clip” in the AI assistant; there you can choose the 9:16 format directly.''')))

# ================================================================ Bisheriger Editor
add('klassisch-schneiden', 'bedienung', CLASSIC, [(VT, None), (README, '30-70'), ('src/components/LibraryList.vue', None)],
    ('Bisheriger Editor: Wie schneide ich ein Video mit Start und Ende?',
     ['bisheriger editor', 'meine videos', 'start setzen', 'ende setzen', 'schneiden', 'schnittmodus', 'schnell verlustfrei', 'genau neu kodieren', 'ausschnitte', 'ausschnitte entfernen', 'ausschnitte behalten'],
     tx('''Im bisherigen Editor („Zum bisherigen Editor“) arbeiten Sie mit der Liste „Meine Videos“:
     1. „+ Videos hochladen“ oder Dateien ins Feld ziehen; ein Klick auf ein Video öffnet es im Editor.
     2. Start und Ende setzen: Zeiten im Format mm:ss.mmm eingeben oder abspielen und „Start setzen“ bzw. „Ende setzen“ auf die Wiedergabeposition klicken. Mehrere Bereiche sammeln Sie unter „Ausschnitte“ mit „Ausschnitt hinzufügen“.
     3. „Aktion“: „Ausschnitte behalten“ oder „Ausschnitte entfernen“.
     4. „Schnittmodus“: „Schnell (verlustfrei)“ kopiert ohne Neu-Kodieren und schneidet an Keyframes; „Genau (neu kodieren)“ schneidet bildgenau (WebM bleibt WebM, sonst MP4).
     5. „Schneiden“: Das Ergebnis ersetzt das Video in der Liste. Danach „Herunterladen“.''')),
    ('Classic editor: how do I cut a video with start and end?',
     ['classic editor', 'my videos', 'set start', 'set end', 'cut', 'cut mode', 'fast lossless', 'accurate re-encode', 'segments', 'remove segments', 'keep segments'],
     tx('''In the classic editor (“Open the classic editor”) you work with the list “My videos”:
     1. “+ Upload videos” or drag files onto the area; a click on a video opens it in the editor.
     2. Set start and end: enter times as mm:ss.mmm or play and click “Set start” or “Set end” at the playback position. Collect several ranges under “Segments” with “Add segment”.
     3. “Action”: “Keep segments” or “Remove segments”.
     4. “Cut mode”: “Fast (lossless)” copies without re-encoding and cuts at keyframes; “Accurate (re-encode)” cuts frame-accurately (WebM stays WebM, otherwise MP4).
     5. “Cut”: the result replaces the video in the list. Then “Download”.''')))

add('klassisch-zusammenfuegen', 'bedienung', CLASSIC, [(README, '70-110'), ('src/components/LibraryRow.vue', None), ('src/components/MergePreviewDialog.vue', None), (CFG, '55-58')],
    ('Bisheriger Editor: Wie füge ich Videos zusammen?',
     ['bisheriger editor', 'zusammenfügen', 'beim zusammenfügen verwenden', 'von bis', 'clip ab', 'übergang', 'lautstärke angleichen', 'reihenfolge', 'höchstens 6'],
     tx('''Im bisherigen Editor:
     1. In „Meine Videos“ bei jedem Video „Beim Zusammenfügen verwenden“ anhaken (höchstens 6 Videos).
     2. Reihenfolge am Griff ⠿ ziehen oder mit ↑/↓ ändern.
     3. Je Video „Von“/„Bis“ (Zeit im Gesamtvideo), „Clip ab“ (Anfang kürzen) und „Tempo“ einstellen; zwischen zwei Videos lässt sich ein eigener Übergang wählen. „Stumm“ ersetzt den Ton eines Videos durch Stille.
     4. Optional „Lautstärke angleichen“ (EBU R128, −16 LUFS), „Ausgabeformat“, „Hintergrundmusik“ und „Animation“ (Standard-Übergang).
     5. „Vorschau“ zeigt eine schnelle, kleinere Fassung; „Zusammenfügen“ erstellt das Video als neuen Eintrag in der Liste.
     Beim Zusammenfügen wird immer neu kodiert; alle Clips bekommen die Auflösung des ersten Videos.''')),
    ('Classic editor: how do I join videos?',
     ['classic editor', 'join', 'use when joining', 'from to', 'clip from', 'transition', 'normalize loudness', 'order', 'at most 6'],
     tx('''In the classic editor:
     1. In “My videos”, check “Use when joining” for each video (at most 6 videos).
     2. Change the order by dragging the ⠿ handle or with ↑/↓.
     3. Per video set “From”/“To” (time in the whole video), “Clip from” (trim the start) and “Speed”; between two videos you can choose a transition of its own. “Mute” replaces a video’s sound with silence.
     4. Optionally “Normalize loudness” (EBU R128, −16 LUFS), “Output format”, “Background music” and “Animation” (default transition).
     5. “Preview” shows a quick, smaller version; “Join” creates the video as a new entry in the list.
     Joining always re-encodes; all clips get the resolution of the first video.''')))

add('klassisch-funktionen', 'bedienung', CLASSIC, [(README, '110-160'), ('src/components/TextPanel.vue', None), ('src/components/GraphicPanel.vue', None), ('src/components/AiPanel.vue', None), ('src/components/ProjectPanel.vue', None)],
    ('Bisheriger Editor: Welche weiteren Funktionen gibt es?',
     ['bisheriger editor', 'bildausschnitt', 'ausgabeformat', 'hintergrundmusik', 'ton ein- und ausblenden', 'tempo anwenden', 'text einbrennen', 'alles einbrennen', 'projekte', 'ki-assistent'],
     tx('''Der bisherige Editor bietet für das markierte Video:
     - „Bildausschnitt“: Rechteck im Video ziehen.
     - „Ausgabeformat“: Original, 16:9, 9:16 oder 1:1, mit „Schwarze Balken“, „Unscharfer Hintergrund“ oder „Zuschneiden“.
     - „Hintergrundmusik“ mit Lautstärke von Musik und Originalton, Ein-/Ausblenden und Wiederholen.
     - „Ton ein- und ausblenden“ mit neun Kurven.
     - Karte „Tempo“ mit „Tempo anwenden“ für das ganze Video.
     - Texte, Formen, Emojis und Bilder, die mit „Text einbrennen“ bzw. „Alles einbrennen“ fest ins Video kommen.
     - „KI-Assistent“ mit Untertiteln und Schnittvorschlägen sowie „Projekte“ zum Speichern.
     Die meisten dieser Funktionen gibt es im Editor mit Timeline flexibler und rückgängig machbar; dort lassen sich Projekte des bisherigen Editors öffnen.''')),
    ('Classic editor: which other features are there?',
     ['classic editor', 'crop', 'output format', 'background music', 'fade audio in and out', 'apply speed', 'burn in text', 'burn in everything', 'projects', 'ai assistant'],
     tx('''The classic editor offers for the selected video:
     - “Crop”: drag a rectangle in the video.
     - “Output format”: Original, 16:9, 9:16 or 1:1, with “Black bars”, “Blurred background” or “Crop to fill”.
     - “Background music” with music and original sound volume, fade in/out and repeat.
     - “Fade audio in and out” with nine curves.
     - The “Speed” card with “Apply speed” for the whole video.
     - Texts, shapes, emojis and images that become part of the video with “Burn in text” or “Burn in everything”.
     - “AI assistant” with subtitles and cut suggestions, and “Projects” for saving.
     Most of these features exist more flexibly and with undo in the timeline editor; projects from the classic editor can be opened there.''')))

# ================================================================ Fehler
add('fehler-upload', 'fehler', HOME, [(MEDIA, '20-140'), ('src/lib/httpError.ts', '1-50'), ('src/lib/mediaApi.ts', None)],
    ('Das Hochladen klappt nicht oder bricht ab. Was kann ich tun?',
     ['upload fehlgeschlagen', 'hochladen fehlgeschlagen', 'upload abgebrochen', 'lädt nicht hoch', 'zu groß', 'übersprungen', 'fehler beim hochladen', 'serverfehler', 'datei abgelehnt', 'dauer unbekannt', 'upload klappt nicht', 'upload geht nicht', 'upload funktioniert nicht', 'upload meines videos', 'mein video lädt nicht hoch'],
     tx('''Mögliche Ursachen und Abhilfe:
     - „Upload fehlgeschlagen.“ oder ein Abbruch: Internetverbindung prüfen und mit „Erneut versuchen“ bzw. neu hochladen. Große Dateien brauchen Zeit; lassen Sie die Seite währenddessen offen.
     - Datei zu groß: Videos und Ton dürfen höchstens 2 GB haben, Bilder 30 MB. Video vorher kürzen oder mit dem Videokonverter verkleinern.
     - „Weder Video, Ton noch Bild …, übersprungen“: Die Datei hat kein unterstütztes Format.
     - Meldung zur unbekannten Dauer oder „weder Bild noch Ton“: Die Datei ist beschädigt oder ungewöhnlich. Mit dem Videokonverter in MP4 umwandeln und neu hochladen.
     - „Zu viele Anfragen in kurzer Zeit …“: einige Minuten warten.
     - Der Speicher auf dem Server ist voll: später erneut versuchen.''')),
    ('Uploading does not work or stops. What can I do?',
     ['upload failed', 'upload cancelled', 'does not upload', 'too large', 'skipped', 'upload error', 'server error', 'file rejected', 'unknown duration'],
     tx('''Possible causes and fixes:
     - “Upload failed.” or a cancellation: check your internet connection and use “Try again” or upload again. Large files take time; keep the page open meanwhile.
     - File too large: videos and audio may be at most 2 GB, images 30 MB. Trim the video first or make it smaller with the Video Converter.
     - “Neither video, audio nor image …, skipped”: the file is not in a supported format.
     - A message about an unknown duration or “neither picture nor sound”: the file is damaged or unusual. Convert it to MP4 with the Video Converter and upload again.
     - “Too many requests in a short time …”: wait a few minutes.
     - The server storage is full: try again later.''')))

add('fehler-datei-weg', 'fehler', HOME, [(CFG, '66-75'), ('src/i18n.ts', '700-737'), ('src/stores/mediaPool.ts', None)],
    ('Meldung „Diese Datei gibt es auf dem Server nicht mehr“: Was ist passiert?',
     ['datei nicht mehr', 'nicht mehr auf dem server', 'datei weg', 'video verschwunden', 'aufgeräumt', 'abgelaufen', 'erneut hochladen', 'medien fehlen', 'mindestens ein video'],
     tx('''Hochgeladene Dateien werden auf dem Server gelöscht, wenn sie etwa 2 Stunden nicht benutzt wurden. Das betrifft auch Bild-Clips und KI-Videos in der Medienliste. Danach erscheint in der Medienliste „Diese Datei gibt es auf dem Server nicht mehr. Bitte entfernen und erneut hochladen.“ Beim Speichern eines Projekts kann eine ähnliche Meldung kommen.
     Abhilfe: Datei entfernen, erneut hochladen und die Clips neu anlegen. KI-Bilder und KI-Videos holen Sie aus der Galerie zurück.
     Vorbeugen: Speichern Sie Ihre Arbeit als Projekt. Projekte enthalten eigene Kopien der Videos und werden nicht automatisch gelöscht.''')),
    ('Message “This file no longer exists on the server”: what happened?',
     ['file no longer', 'no longer on the server', 'file gone', 'video disappeared', 'cleaned up', 'expired', 'upload again', 'media missing', 'at least one video'],
     tx('''Uploaded files are deleted on the server when they have not been used for about 2 hours. This also applies to image clips and AI videos in the media list. The media list then shows “This file no longer exists on the server. Please remove it and upload again.” A similar message can appear when saving a project.
     Fix: remove the file, upload it again and recreate the clips. AI images and AI videos can be taken from the gallery again.
     Prevention: save your work as a project. Projects contain their own copies of the videos and are not deleted automatically.''')))

add('fehler-vorschau', 'fehler', HOME, [('src/preview/player.ts', '10-20'), (PP, None), ('src/i18n.ts', '1330-1360')],
    ('Die Vorschau lädt nicht oder bleibt schwarz. Was kann ich tun?',
     ['vorschau lädt nicht', 'vorschau schwarz', 'vorschau geht nicht', 'kann die vorschau nicht abspielen', 'mse', 'ruckelt', 'hängt', 'wird gerendert', 'vorschau langsam', 'vorschau wird vorbereitet'],
     tx('''- „Vorschau wird auf dem Server gerendert …“: Der Server rechnet die Abschnitte gerade. Bei langen oder aufwendigen Timelines (viele Spuren, Bild-in-Bild, „Volle Auflösung“) dauert das länger. Schalten Sie „Volle Auflösung“ aus, damit die Vorschau schneller wird.
     - „Vorschau wird vorbereitet …“ in der Medienliste: Für frisch hochgeladene Videos entstehen erst Vorschau-Kopie und Wellenform. Kurz warten; bei „Vorschau konnte nicht vorbereitet werden“ hilft „Erneut versuchen“.
     - „Die Vorschau ist auf diesem Gerät nicht verfügbar. Schneiden und Exportieren funktionieren trotzdem.“: Der Browser unterstützt die nötige Wiedergabe nicht (z. B. ein iPhone mit iOS vor 17.1). Für die Vorschau nutzen Sie Chrome, Edge oder Firefox am Computer.
     - Leere Timeline: „Legen Sie einen Clip auf die Timeline, dann erscheint hier die Vorschau.“
     Den Export betrifft das nicht; er läuft unabhängig von der Vorschau auf dem Server.''')),
    ('The preview does not load or stays black. What can I do?',
     ['preview not loading', 'preview black', 'preview not working', 'cannot play the preview', 'mse', 'stutters', 'hangs', 'rendering', 'preview slow', 'preparing preview'],
     tx('''- “Rendering the preview on the server …”: the server is rendering the segments. Long or complex timelines (many tracks, picture-in-picture, “Full resolution”) take longer. Switch off “Full resolution” to make the preview faster.
     - “Preparing preview …” in the media list: for freshly uploaded videos the preview copy and waveform are created first. Wait a moment; if “The preview could not be prepared” appears, “Try again” helps.
     - “The preview is not available on this device. Cutting and exporting still work.”: the browser does not support the required playback (for example an iPhone with iOS before 17.1). For the preview use Chrome, Edge or Firefox on a computer.
     - Empty timeline: “Put a clip on the timeline and the preview appears here.”
     The export is not affected; it runs on the server independently of the preview.''')))

add('fehler-export', 'fehler', HOME, [('server/src/routes/render.ts', '60-198'), (EX, '100-200'), ('src/lib/httpError.ts', None)],
    ('Der Export schlägt fehl oder der Download klappt nicht. Was hilft?',
     ['export fehlgeschlagen', 'export klappt nicht', 'server ausgelastet', 'download fehlgeschlagen', 'speichern fehlgeschlagen', 'ergebnis nicht verfügbar', 'export bricht ab', 'grafik liegt nicht mehr', 'timeline überschreitet'],
     tx('''- „Server ausgelastet. Bitte gleich erneut versuchen.“: Es laufen schon andere Exporte. Kurz warten und „Erneut versuchen“.
     - Hinweis, dass die Timeline das Limit überschreitet: Die Timeline ist länger als 4 Stunden; kürzen oder in Teilen exportieren.
     - „Die Timeline ist leer.“: zuerst einen Clip auf die Timeline legen.
     - „Eine Grafik liegt nicht mehr auf dem Server“: einfach erneut exportieren; der Editor lädt die Grafik neu hoch.
     - „Speichern fehlgeschlagen … Bitte das Video erneut exportieren.“ oder „Ergebnis nicht verfügbar“: Die fertige Datei wird nach dem ersten Herunterladen bzw. nach etwa 30 Minuten gelöscht. Neu exportieren und gleich herunterladen.
     - Meldung zu einer Datei, die es nicht mehr gibt: siehe „Diese Datei gibt es auf dem Server nicht mehr“.''')),
    ('The export fails or the download does not work. What helps?',
     ['export failed', 'export not working', 'server busy', 'download failed', 'saving failed', 'result not available', 'export stops', 'graphic no longer', 'timeline exceeds'],
     tx('''- A message that the server is busy: other exports are already running. Wait a moment and “Try again”.
     - A message that the timeline exceeds the limit: the timeline is longer than 4 hours; shorten it or export it in parts.
     - A message that the timeline is empty: put a clip on the timeline first.
     - A message that a graphic is no longer on the server: simply export again; the editor uploads the graphic again.
     - “Saving failed … Please export the video again.” or a message that the result is not available: the finished file is deleted after the first download or after about 30 minutes. Export again and download right away.
     - A message about a file that no longer exists: see “This file no longer exists on the server”.''')))

add('fehler-mikrofon', 'fehler', HOME, [('src/components/timeline/VoiceRecorder.vue', None), ('src/lib/voiceRecording.ts', None)],
    ('Die Sprachaufnahme funktioniert nicht. Was kann ich tun?',
     ['mikrofon geht nicht', 'kein mikrofon', 'zugriff verweigert', 'mikrofon erlauben', 'aufnahme fehlgeschlagen', 'aufnahme zu kurz', 'kann nicht aufnehmen', 'mikrofonzugriff'],
     tx('''Je nach Meldung:
     - „Der Zugriff auf das Mikrofon wurde nicht erlaubt.“: Im Browser die Mikrofon-Freigabe für kodinitools.com erlauben (meist über das Schloss- oder Kamera-Symbol in der Adressleiste) und die Aufnahme neu starten.
     - „Kein Mikrofon gefunden.“: Mikrofon anschließen bzw. im Betriebssystem auswählen.
     - „Dieser Browser kann nicht mit dem Mikrofon aufnehmen.“: einen aktuellen Browser wie Chrome, Edge oder Firefox verwenden.
     - „Die Aufnahme war zu kurz.“: etwas länger aufnehmen.
     - „Die Aufnahme ist fehlgeschlagen.“: Seite neu laden (vorher das Projekt speichern) und erneut versuchen.
     Eine Aufnahme darf höchstens 10 Minuten dauern.''')),
    ('Voice recording does not work. What can I do?',
     ['microphone not working', 'no microphone', 'access denied', 'allow microphone', 'recording failed', 'recording too short', 'cannot record', 'microphone access'],
     tx('''Depending on the message:
     - “Microphone access was not allowed.”: allow microphone access for kodinitools.com in the browser (usually via the lock or camera icon in the address bar) and start the recording again.
     - “No microphone found.”: connect a microphone or select it in the operating system.
     - “This browser cannot record from the microphone.”: use a current browser such as Chrome, Edge or Firefox.
     - “The recording was too short.”: record a little longer.
     - “The recording failed.”: reload the page (save the project first) and try again.
     A recording may last at most 10 minutes.''')))

add('fehler-ki', 'fehler', HOME, [(AIR, None), (AI, None), ('src/i18n.ts', '491-575')],
    ('Eine KI-Funktion meldet einen Fehler oder findet nichts. Was hilft?',
     ['ki fehler', 'ki geht nicht', 'keine sprache gefunden', 'keine untertitel', 'ki-anfrage fehlgeschlagen', 'nicht eingerichtet', 'keine vorschläge', 'falsche sprache', 'dauert lange', 'tageslimit', 'limit erreicht'],
     tx('''- „Dafür in der Timeline genau einen Clip mit Ton anklicken …“: Markieren Sie genau ein Video oder einen Ton-Clip, nicht zusammen mit Texten oder Bildern.
     - „Keine Sprache gefunden“: Im Ton dieses Clips ist keine Sprache. Liegt sie auf einer anderen Spur (Sprachaufnahme, KI-Sprecher), markieren Sie dort den Ton-Clip.
     - Falsche Sprache erkannt: unter „Sprache im Video“ die Sprache fest wählen und „Neu erkennen“.
     - „Keine Schnittvorschläge – das Video ist schon gut geschnitten.“ bzw. „Keine passenden Stellen gefunden.“: Es gibt nichts Passendes; ggf. „Pausen ab“ verkleinern oder „Stille finden“ nutzen.
     - Meldung, dass eine Funktion auf dem Server nicht eingerichtet ist, oder „Die KI-Anfrage ist fehlgeschlagen.“: Die Funktion steht gerade nicht zur Verfügung; später erneut versuchen. Bitte melden Sie das über das Kontaktformular.
     - „Das Tageslimit für KI-Funktionen ist erreicht. Bitte morgen erneut versuchen.“: Für KI-Texte, -Bilder, -Videos und -Stimmen gilt eine Tagesgrenze je Browser und für alle Besucher zusammen. Die Spracherkennung zählt nicht dazu.
     Die Spracherkennung dauert je nach Länge einige Minuten, KI-Videos meist 1 bis 3 Minuten.''')),
    ('An AI feature shows an error or finds nothing. What helps?',
     ['ai error', 'ai not working', 'no speech found', 'no subtitles', 'ai request failed', 'not set up', 'no suggestions', 'wrong language', 'takes long', 'daily limit', 'limit reached'],
     tx('''- A message to click exactly one clip with sound: select exactly one video or audio clip, not together with texts or images.
     - “No speech found”: there is no speech in this clip’s sound. If it is on another track (voice recording, AI voice-over), select the audio clip there.
     - Wrong language detected: choose the language explicitly under “Language in the video” and recognise again.
     - A message that there are no cut suggestions or no suitable moments: there is nothing that fits; reduce “Pauses from” if needed or use “Find silence”.
     - A message that a feature is not set up on the server, or that the AI request failed: the feature is currently unavailable; try again later. Please report it via the contact form.
     - “The daily limit for AI features is reached. Please try again tomorrow.”: AI texts, images, videos and voices have a daily limit per browser and for all visitors together. Speech recognition does not count towards it.
     Speech recognition takes a few minutes depending on the length, AI videos usually 1 to 3 minutes.''')))

add('fehler-projekt', 'fehler', HOME, [(PD, None), ('src/stores/timelineProjects.ts', None), ('src/timeline/convertClassic.ts', None)],
    ('Beim Öffnen oder Speichern eines Projekts kommt eine Meldung. Was bedeutet sie?',
     ['projekt fehler', 'projekt öffnen fehler', 'dateien fehlten', 'automatisches speichern fehlgeschlagen', 'nicht übernommen', 'projekt lässt sich nicht öffnen', 'leeres projekt', 'zu viele dateien'],
     tx('''- „Projekt geöffnet, aber … Datei(en) fehlten“ bzw. fehlende Dateien beim Öffnen: Diese Teile wurden ausgelassen. Das automatische Speichern pausiert, bis Sie selbst „Speichern“ klicken, damit der Verlust nicht festgeschrieben wird.
     - „Automatisches Speichern fehlgeschlagen“ (rotes ●): Verbindung prüfen und im Projekt-Dialog von Hand speichern.
     - „Laden Sie zuerst ein Video hoch – ein leeres Projekt wird nicht gespeichert.“
     - „Zu viele Dateien: Ein Projekt fasst höchstens 50 Videos und 200 Bilder.“
     - „Nicht übernommen: …“ bei Projekten des bisherigen Editors: Diese Teile (z. B. Hintergrundmusik, Ton-Blende, Zuschnitt) ließen sich nicht umwandeln; setzen Sie sie im neuen Editor neu.
     - „Dieses Projekt lässt sich im neuen Editor nicht öffnen.“: Das Projekt ist beschädigt oder unvollständig.''')),
    ('A message appears when opening or saving a project. What does it mean?',
     ['project error', 'project open error', 'files were missing', 'automatic saving failed', 'not carried over', 'project cannot be opened', 'empty project', 'too many files'],
     tx('''- “Project opened, but … file(s) were missing” or missing files when opening: these parts were left out. Automatic saving pauses until you click “Save” yourself, so the loss is not written in.
     - “Automatic saving failed” (red ●): check the connection and save manually in the project dialog.
     - “Upload a video first – an empty project is not saved.”
     - “Too many files: a project holds at most 50 videos and 200 images.”
     - “Not carried over: …” for projects from the classic editor: these parts (e.g. background music, audio fade, crop) could not be converted; set them again in the new editor.
     - “This project cannot be opened in the new editor.”: the project is damaged or incomplete.''')))

add('eigener-bereich', 'fehler', HOME, [('server/src/lib/owner.ts', None, C2), ('server/src/routes/projects.ts', None, C2), ('server/src/routes/shares.ts', None, C2), ('server/src/routes/audioLibrary.ts', None, C2), ('src/i18n.ts', '1510-1520', C2)],
    ('Meine Projekte, geteilten Videos oder MP3s sind im Video-Cutter nicht mehr in der Liste. Warum?',
     ['projekte weg', 'projekte verschwunden', 'projekt fehlt', 'liste leer', 'anderer browser', 'anderes gerät', 'anderer computer', 'cookies gelöscht', 'privates fenster', 'inkognito', 'projekte auf anderem gerät', 'sieht jemand meine projekte'],
     tx('''Projekte, die Liste „Geteilte Videos“, der Ton-Ordner und die KI-Galerie gehören zu dem Browser, in dem sie angelegt wurden. Der Video-Cutter erkennt den Browser an einer zufälligen Kennung, die als Cookie abgelegt ist; ein Konto gibt es nicht.
     Die Listen sind deshalb leer,
     - wenn Sie einen anderen Browser oder ein anderes Gerät nutzen,
     - wenn Sie die Website-Daten (Cookies) gelöscht haben,
     - in einem privaten Fenster (Inkognito).
     Öffnen Sie den Video-Cutter wieder in dem Browser, in dem Sie gearbeitet haben. Wurden die Cookies gelöscht, lassen sich die Einträge nicht mehr zuordnen.
     Andere Besucher sehen Ihre Projekte, MP3s und die Liste Ihrer geteilten Videos nicht. Einen Link zum Teilen kann dagegen jeder öffnen, der ihn kennt.
     Um ein fertiges Video auf ein anderes Gerät zu bringen, exportieren Sie es und laden es herunter oder nutzen „Link zum Teilen“.''')),
    ('My projects, shared videos or MP3s are no longer in the list in the Video Cutter. Why?',
     ['projects gone', 'projects disappeared', 'project missing', 'list empty', 'other browser', 'other device', 'another computer', 'cookies deleted', 'private window', 'incognito', 'projects on another device', 'can others see my projects'],
     tx('''Projects, the “Shared videos” list, the audio folder and the AI gallery belong to the browser in which they were created. The Video Cutter recognises the browser by a random identifier stored as a cookie; there is no account.
     The lists are therefore empty
     - when you use another browser or another device,
     - when you have deleted the website data (cookies),
     - in a private (incognito) window.
     Open the Video Cutter again in the browser you worked in. If the cookies were deleted, the entries can no longer be assigned.
     Other visitors do not see your projects, MP3s or the list of your shared videos. A share link, however, can be opened by anyone who knows it.
     To bring a finished video to another device, export and download it or use “Share link”.''')))



def build(items):
    out = []
    for slug, topic, url, paths, de, en in items:
        for lang, (title, kw, content) in (('de', de), ('en', en)):
            assert len(content) <= 2500, (slug, lang, len(content))
            u = url + ('?lang=en' if lang == 'en' else '')
            out.append({
                'id': f'{TOOL}.{topic}.{slug}.{lang}', 'tool_id': TOOL, 'lang': lang,
                'topic': topic, 'status': 'entwurf', 'title': title,
                'keywords': list(dict.fromkeys(kw)),
                'public_url': u,
                'content': content,
                'facts': [],
                'provenance': prov(paths),
            })
    return out


if __name__ == '__main__':
    f = sys.argv[1]
    d = json.load(open(f)) if os.path.exists(f) else {'tool_id': TOOL, 'sections': []}
    new = build(T)
    ids = {s['id'] for s in new}
    assert len(ids) == len(new), 'doppelte IDs'
    d['sections'] = [s for s in d['sections'] if s['id'] not in ids] + new
    with open(f, 'w', encoding='utf8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=2)
        fh.write('\n')
    print(len(new), 'Abschnitte,', len(d['sections']), 'gesamt in', f)
