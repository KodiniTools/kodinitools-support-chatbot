"""Ergänzungen für Tools ohne öffentliche FAQ/Blog-Texte (PDF-Editor, Favicon-Generator, Bildergalerie).
Quelle sind die Oberflächentexte und der Code der Tools. Schreibt kb/sections/<tool>.extra.json."""
from _lib import sec, write, prov

# ---------- PDF-Editor ----------
P = 'PDF-EDITOR'
PL = ('src/i18n/locales/de.ts', 'src/i18n/locales/en.ts')
write('pdf-editor',
 sec('pdf-editor', 'ueberblick', 'funktionen', '/pdf-editor/',
  ('Was kann der PDF-Editor?', ['pdf','funktionen','zusammenführen','unterschreiben','bearbeiten','seiten','drucken'],
   '''Der PDF-Editor bearbeitet PDFs direkt im Browser, kostenlos und ohne Anmeldung:
- Seiten organisieren: mehrere PDFs zusammenführen, Seiten per Ziehen sortieren, drehen und löschen.
- Inhalte ergänzen: Text einfügen, vorhandene Textzeilen ändern („Text bearbeiten“), Bilder (PNG, JPEG, WebP, GIF) einfügen, Bereiche markieren oder abdecken.
- Unterschreiben: eine Signatur zeichnen oder als Bild laden und auf der Seite platzieren.
- Neues Dokument: leere Seiten in A4, A5, A3, US Letter oder US Legal, hoch oder quer, anlegen und selbst gestalten.
- Scan oder Foto als neue Seite übernehmen; auf Handy und Tablet öffnet sich dafür die Kamera.
- Ausgabe: „Exportieren“, „Drucken“ oder „Teilen“, jeweils für alle Seiten, nur markierte Seiten oder nur die aktuelle Seite.
Hinweis: „Abdecken“ verdeckt nur optisch; der Inhalt darunter bleibt in der PDF auslesbar.'''),
  ('What can the PDF Editor do?', ['pdf','features','merge','sign','edit','pages','print'],
   '''The PDF Editor edits PDFs right in your browser, free and without sign-up:
- Organise pages: merge several PDFs, sort pages by dragging, rotate and delete them.
- Add content: insert text, change existing text lines (“Edit text”), insert images (PNG, JPEG, WebP, GIF), highlight or cover areas.
- Sign: draw a signature or load it as an image and place it on the page.
- New document: create blank pages in A4, A5, A3, US Letter or US Legal, portrait or landscape, and design them yourself.
- Add a scan or photo as a new page; on phones and tablets the camera opens for this.
- Output: “Export”, “Print” or “Share”, each for all pages, only marked pages or only the current page.
Note: “Cover” only hides content visually; the content underneath can still be read from the PDF.'''),
  prov(P, f'{PL[0]}:16-29,93-173,209-228', PL[1]))
 + sec('pdf-editor', 'bedienung', 'unterschreiben', '/pdf-editor/app',
  ('Eine PDF unterschreiben', ['unterschreiben','signatur','unterschrift','signieren','pdf'],
   '''1. Öffnen Sie die PDF mit „PDF öffnen“.
2. Wählen Sie das Werkzeug „Signatur“ (Taste S).
3. Zeichnen Sie Ihre Unterschrift mit Maus, Stift oder Finger, oder laden Sie mit „Bild hochladen“ ein Bild Ihrer Unterschrift (PNG oder JPEG, höchstens 5 MB). „Leeren“ setzt das Feld zurück, „Übernehmen“ speichert die Signatur.
4. Klicken Sie auf die Stelle der Seite, an der die Signatur stehen soll. Mit „Verschieben“ (Taste V) ändern Sie danach Position und Größe.
5. Eine neue Signatur zeichnen Sie mit Umschalt+S.
6. Speichern Sie die PDF mit „Exportieren“ (Strg+S).
Die Signatur ist eine eingefügte Grafik, keine qualifizierte elektronische Signatur.'''),
  ('Sign a PDF', ['sign','signature','pdf','draw signature'],
   '''1. Open the PDF with “Open PDF”.
2. Choose the “Signature” tool (key S).
3. Draw your signature with mouse, pen or finger, or load an image of it with “Upload image” (PNG or JPEG, up to 5 MB). “Clear” resets the field, “Apply” keeps the signature.
4. Click the spot on the page where the signature should go. Use “Move” (key V) afterwards to change position and size.
5. Press Shift+S to draw a new signature.
6. Save the PDF with “Export” (Ctrl+S).
The signature is an inserted graphic, not a qualified electronic signature.'''),
  prov(P, f'{PL[0]}:141-142,172-173,230-237', PL[1]))
 + sec('pdf-editor', 'bedienung', 'text', '/pdf-editor/app',
  ('Text in eine PDF einfügen oder ändern', ['text','einfügen','ändern','schrift','pdf','bearbeiten'],
   '''- Neuen Text einfügen: Werkzeug „Text“ (Taste T) wählen und auf die Seite klicken.
- Vorhandenen Text ändern: Werkzeug „Text bearbeiten“ (Taste E) wählen und die Textzeile anklicken.
- Format: Für ausgewählten Text stellen Sie Schrift, Größe, Textfarbe, Fett, Kursiv und die Ausrichtung (links, zentriert, rechts) ein.
- Position: Die Position lässt sich in Millimetern eingeben (X ab linkem, Y ab oberem Seitenrand). Pfeiltasten verschieben ein ausgewähltes Element, Strg+D dupliziert es, Entf löscht es.
- „Rückgängig“ (Strg+Z) und „Wiederholen“ (Strg+Y) stehen jederzeit bereit.
Meldet der Export „Die Schrift konnte nicht geladen werden“, prüfen Sie die Internetverbindung und exportieren Sie erneut; bei „nicht in das PDF eingebettet“ wählen Sie eine andere Schrift.'''),
  ('Add or change text in a PDF', ['text','insert','change','font','pdf','edit'],
   '''- Add new text: choose the “Text” tool (key T) and click on the page.
- Change existing text: choose “Edit text” (key E) and click the text line.
- Format: for selected text you set font, size, text colour, bold, italic and alignment (left, centre, right).
- Position: you can enter the position in millimetres (X from the left, Y from the top edge). Arrow keys move a selected element, Ctrl+D duplicates it, Delete removes it.
- “Undo” (Ctrl+Z) and “Redo” (Ctrl+Y) are always available.
If export reports that the font could not be loaded, check your internet connection and export again; if it could not be embedded, choose a different font.'''),
  prov(P, f'{PL[0]}:69-72,111-147,161-167', PL[1]))
 + sec('pdf-editor', 'bedienung', 'exportieren-drucken-teilen', '/pdf-editor/app',
  ('PDF exportieren, drucken oder teilen', ['exportieren','speichern','drucken','teilen','seiten','auswahl'],
   '''- „Exportieren“ (Strg+S), „Drucken“ (Strg+P) und „Teilen“ fragen jeweils: „Alle Seiten“, „Nur markierte Seiten“ oder „Nur aktuelle Seite“.
- Seiten markieren Sie in der Seitenleiste per Häkchen (Taste M, alle mit Strg+A).
- Drucken: Es wird mit allen Änderungen gedruckt; Drucker, Papierformat und Ausrichtung wählen Sie danach im Druckdialog des Browsers.
- Teilen: Es öffnet sich das Teilen-Menü Ihres Geräts (z. B. Mail, Messenger, AirDrop). Die PDF wird dabei nicht hochgeladen. Kann der Browser nicht direkt teilen, wird die PDF heruntergeladen.'''),
  ('Export, print or share a PDF', ['export','save','print','share','pages','selection'],
   '''- “Export” (Ctrl+S), “Print” (Ctrl+P) and “Share” each ask: “All pages”, “Only marked pages” or “Only current page”.
- Mark pages in the sidebar with the checkbox (key M, all with Ctrl+A).
- Print: everything is printed with your changes; choose printer, paper size and orientation afterwards in the browser’s print dialog.
- Share: your device’s share menu opens (for example mail, messenger, AirDrop). The PDF is not uploaded. If the browser cannot share directly, the PDF is downloaded instead.'''),
  prov(P, f'{PL[0]}:152-158,175-207,248-249', PL[1]))
 + sec('pdf-editor', 'fehler', 'meldungen', '/pdf-editor/app',
  ('Fehlermeldungen im PDF-Editor', ['fehler','verschlüsselt','passwort','zu groß','öffnen','bild'],
   '''- „Die PDF ist verschlüsselt bzw. geschützt und kann nicht bearbeitet werden.“ oder „Die PDF ist passwortgeschützt.“: Geschützte PDFs lassen sich nicht bearbeiten. Heben Sie den Schutz vorher in dem Programm auf, mit dem die PDF erstellt wurde.
- „Datei ist zu groß (max. 100 MB).“: Die PDF überschreitet 100 MB.
- „Keine PDF- oder Bilddatei.“ oder „Die Datei ist keine gültige PDF oder beschädigt.“: Die Datei ist keine PDF oder defekt.
- Bilder: „Nur PNG, JPEG, WebP oder GIF werden unterstützt.“ und „Das Bild ist zu groß (max. 20 MB).“
- Signatur-Bilder: nur PNG oder JPEG, höchstens 5 MB.
- „Teilen war nicht möglich. Die PDF wurde stattdessen heruntergeladen.“: Ihr Browser unterstützt das direkte Teilen nicht.'''),
  ('Error messages in the PDF Editor', ['error','encrypted','protected','too large','open','image'],
   '''- “The PDF is encrypted or protected and cannot be edited.” or “The PDF is password protected.”: protected PDFs cannot be edited. Remove the protection first in the program that created the PDF.
- “File is too large (max. 100 MB).”: the PDF exceeds 100 MB.
- “Not a PDF or image file.” or “The file is not a valid PDF or is damaged.”: the file is not a PDF or is broken.
- Images: only PNG, JPEG, WebP or GIF, up to 20 MB.
- Signature images: only PNG or JPEG, up to 5 MB.
- “Sharing was not possible. The PDF was downloaded instead.”: your browser does not support direct sharing.'''),
  prov(P, f'{PL[0]}:46-76,235-236', PL[1]),
  facts=['pdf-editor.max_pdf_mb','pdf-editor.max_image_mb','pdf-editor.max_signature_mb'])
 + sec('pdf-editor', 'bedienung', 'tastenkuerzel', '/pdf-editor/app',
  ('Tastenkürzel im PDF-Editor', ['tastenkürzel','shortcuts','tastatur','kürzel'],
   '''Die Übersicht öffnen Sie mit ? oder F1. Auf dem Mac gilt ⌘ statt Strg.
- Datei: O oder Strg+O öffnen/hinzufügen, F Scan/Foto, N neues Dokument bzw. neue Seite, Strg+S exportieren, Strg+P oder P drucken.
- Werkzeuge: V Verschieben, E Text bearbeiten, T Text, H Markieren, A Abdecken, S Signatur, Umschalt+S Signatur neu, B Bild.
- Auswahl: Pfeiltasten verschieben, Strg+D duplizieren, Entf löschen, Esc Auswahl aufheben.
- Seiten: Alt+↑/↓ verschieben, Umschalt+L/R drehen, Umschalt+Entf löschen, M markieren, Strg+A alle markieren.
- Ansicht: Strg+Z rückgängig, Strg+Y wiederholen, + und − zoomen, 0 für 100 %.
Buchstaben-Kürzel wirken nicht, solange ein Eingabefeld aktiv ist; Esc verlässt das Feld.'''),
  ('Keyboard shortcuts in the PDF Editor', ['keyboard shortcuts','shortcuts','keys','hotkeys'],
   '''Open the overview with ? or F1. On a Mac use ⌘ instead of Ctrl.
- File: O or Ctrl+O open/add, F scan/photo, N new document or new page, Ctrl+S export, Ctrl+P or P print.
- Tools: V move, E edit text, T text, H highlight, A cover, S signature, Shift+S new signature, B image.
- Selection: arrow keys move, Ctrl+D duplicate, Delete remove, Esc deselect.
- Pages: Alt+↑/↓ move, Shift+L/R rotate, Shift+Delete remove, M mark, Ctrl+A mark all.
- View: Ctrl+Z undo, Ctrl+Y redo, + and − zoom, 0 for 100 %.
Letter shortcuts do not work while an input field is active; Esc leaves the field.'''),
  prov(P, f'{PL[0]}:93-173,248-306', PL[1], 'src/components/ShortcutHelp.vue')),
 suffix='.extra')

# ---------- Favicon-Generator ----------
F = 'Favicon-Tool'
FL = ('src/locales/de.ts', 'src/locales/en.ts')
write('favicon-tool',
 sec('favicon-tool', 'ueberblick', 'formate', '/favicon-tool/',
  ('Favicon-Generator: Formate, Größen und Paketinhalt', ['favicon','formate','ico','png','svg','größen','paket'],
   '''Quelle: ein Bild (PNG, JPG, WebP, GIF, BMP oder SVG, höchstens 10 MB) oder Text bzw. ein Emoji.
Einzelne Datei: ICO, PNG, WebP, GIF, BMP oder SVG.
- favicon.ico enthält als einzelne Datei standardmäßig die Größen 16, 32, 48 und 64 px; wählbar sind 16, 24, 32, 48, 64, 128 und 256 px.
- Bei PNG, WebP, GIF und BMP werden mehrere Größen als ZIP geliefert.
- GIF kennt nur ganz oder gar nicht transparente Pixel; weiche Kanten werden hart. BMP hat keine Transparenz; transparente Flächen werden weiß bzw. in der Hintergrundfarbe gefüllt.
- SVG ist skalierbar und immer eine Datei. Ein hochgeladenes SVG bleibt ohne Gestaltung als Vektorgrafik erhalten, sonst wird das Bild eingebettet.
Komplettes Favicon-Paket (ZIP): favicon.ico (16, 32, 48 px), PNG 16 und 32 px, Apple-Touch-Icon 180 px, Android-Icons 192 und 512 px (auch maskable), site.webmanifest, HTML-Code und bei SVG-Quelle favicon.svg.'''),
  ('Favicon Generator: formats, sizes and package contents', ['favicon','formats','ico','png','svg','sizes','package'],
   '''Source: an image (PNG, JPG, WebP, GIF, BMP or SVG, up to 10 MB) or text or an emoji.
Single file: ICO, PNG, WebP, GIF, BMP or SVG.
- As a single file, favicon.ico contains the sizes 16, 32, 48 and 64 px by default; 16, 24, 32, 48, 64, 128 and 256 px can be chosen.
- For PNG, WebP, GIF and BMP, several sizes are delivered as a ZIP.
- GIF only knows fully transparent or opaque pixels; soft edges become hard. BMP has no transparency; transparent areas are filled with white or the background colour.
- SVG is scalable and always one file. An uploaded SVG stays a vector graphic if you apply no styling; otherwise the image is embedded.
Complete favicon package (ZIP): favicon.ico (16, 32, 48 px), PNG 16 and 32 px, Apple touch icon 180 px, Android icons 192 and 512 px (also maskable), site.webmanifest, HTML code and, for an SVG source, favicon.svg.'''),
  prov(F, f'{FL[0]}:6-55', FL[1], 'favicon_core.py:18-20'))
 + sec('favicon-tool', 'bedienung', 'text-emoji', '/favicon-tool/app',
  ('Ein Favicon aus Text oder Emoji erstellen und prüfen', ['favicon','text','emoji','buchstabe','vorschau','gestaltung'],
   '''1. Wählen Sie bei „Quelle“ die Option „Text / Emoji“.
2. Geben Sie einen Text oder ein Emoji ein, zum Beispiel „K“ oder 🚀, und wählen Sie „Textfarbe“ und „Schrift“.
3. Unter „Gestaltung“ stellen Sie „Hintergrundfarbe“, „Innenabstand“ und „Eckenradius“ ein; „Zurücksetzen“ stellt den Ausgangswert wieder her.
4. Die „Live-Vorschau“ zeigt das Icon in Originalgrößen, in hellen und dunklen Browser-Tabs und auf dem Startbildschirm.
5. Laden Sie eine einzelne Datei oder mit „Paket herunterladen (ZIP)“ das komplette Paket. Den HTML-Code für Ihre Website übernehmen Sie mit „Kopieren“.
Kann eine Schrift nicht geladen werden, verwendet das Tool automatisch die Systemschrift.'''),
  ('Create and check a favicon from text or an emoji', ['favicon','text','emoji','letter','preview','styling'],
   '''1. Under “Source”, choose “Text / Emoji”.
2. Enter text or an emoji, for example “K” or 🚀, and choose text colour and font.
3. Under styling, set background colour, padding and corner radius; “Reset” restores the default.
4. The live preview shows the icon in its original sizes, in light and dark browser tabs and on the home screen.
5. Download a single file, or the complete package with the ZIP download. Copy the HTML code for your website with “Copy”.
If a font cannot be loaded, the tool falls back to the system font.'''),
  prov(F, f'{FL[0]}:8-60', FL[1]))
 + sec('favicon-tool', 'fehler', 'meldungen', '/favicon-tool/app',
  ('Fehlermeldungen im Favicon-Generator', ['fehler','zu groß','vorschau','zeitüberschreitung','größe'],
   '''- „Datei zu groß (max. 10 MB).“: Verwenden Sie ein kleineres Bild.
- „Vorschau nicht möglich – Datei ist evtl. kein gültiges Bild.“: Die Datei ist beschädigt oder kein unterstütztes Bildformat.
- „Mindestens eine Größe auswählen.“: Wählen Sie unter „Größen (px)“ mindestens eine Größe.
- „Bitte Text oder Emoji eingeben.“: Im Modus „Text / Emoji“ fehlt der Inhalt.
- „Zeitüberschreitung – bitte erneut versuchen.“ oder „Konvertierung fehlgeschlagen“: Versuchen Sie es erneut, eventuell mit einem kleineren Bild.
- „Kopieren nicht möglich – bitte manuell markieren.“: Markieren Sie den HTML-Code und kopieren Sie ihn selbst.'''),
  ('Error messages in the Favicon Generator', ['error','too large','preview','timeout','size'],
   '''- “File too large (max. 10 MB).”: use a smaller image.
- “Preview not possible – the file may not be a valid image.”: the file is damaged or not a supported image format.
- “Select at least one size.”: choose at least one size.
- “Please enter text or an emoji.”: the content is missing in text/emoji mode.
- “Timeout – please try again.” or “Conversion failed”: try again, possibly with a smaller image.
- “Copying not possible – please select manually.”: select the HTML code and copy it yourself.'''),
  prov(F, f'{FL[0]}:16-74', FL[1]),
  facts=['favicon-tool.max_mb']),
 suffix='.extra')

# ---------- Bildergalerie ----------
G = 'Kodini-Bildergalerie'
GL = ('src/i18n/locales/de.ts', 'src/i18n/locales/en.ts')
write('bildergalerie',
 sec('bildergalerie', 'bedienung', 'ansehen-slideshow', '/bildergalerie/',
  ('Bildergalerie durchsuchen und als Slideshow ansehen', ['galerie','kategorie','slideshow','ansicht','vollbild','unterkategorie'],
   '''- Wählen Sie auf der Übersicht eine Kategorie. Innerhalb einer Kategorie filtern Sie nach Unterkategorien („Alle“ zeigt alles, „Filter aufheben“ setzt zurück).
- Mit „Ansicht“ wechseln Sie zwischen „Rasteransicht“ und „Listenansicht“. Bei vielen Bildern blättern Sie mit „Zurück“ und „Weiter“.
- Ein Klick auf ein Bild öffnet die Großansicht mit „Bildinformationen“ wie Format und Auflösung.
- „Slideshow starten“ zeigt die Bilder nacheinander: ← und → blättern, Leertaste startet oder pausiert, F schaltet Vollbild ein, Esc schließt.'''),
  ('Browse the gallery and view it as a slideshow', ['gallery','category','slideshow','view','fullscreen','subcategory'],
   '''- Choose a category on the overview. Within a category you can filter by subcategory (“All” shows everything, clearing the filter resets it).
- Switch between grid and list view. With many images, page through with “Previous” and “Next”.
- Clicking an image opens the large view with image information such as format and resolution.
- “Start slideshow” shows the images one after another: ← and → navigate, Space plays or pauses, F toggles fullscreen, Esc closes.'''),
  prov(G, f'{GL[0]}:40-80,104-106,143-159', GL[1]))
 + sec('bildergalerie', 'bedienung', 'uebergabe', '/bildergalerie/',
  ('Bilder aus der Galerie in anderen KodiniTools bearbeiten', ['übergeben','merken','collage','bildkonverter','batch','farben','senden'],
   '''Bilder ohne Preis können Sie direkt in anderen KodiniTools öffnen: „Im Collage Maker öffnen“, „Im Bildkonverter öffnen“, „In der Batchbearbeitung öffnen“ oder „Im Color Extractor öffnen“.
Für mehrere Bilder klicken Sie in der Großansicht auf „Für mehrere Bilder merken“. Die gemerkten Bilder senden Sie gesammelt mit „An {Tool} senden“; höchstens 20 Bilder pro Übergabe.
- Verkäufliche Bilder können nicht an andere Tools übergeben werden.
- „Der Browser erlaubt keine Übergabe“: Ihr Browser sperrt den Speicher, zum Beispiel im privaten Modus.
- „Die Bilder sind zusammen zu groß für die Übergabe“: Wählen Sie weniger Bilder aus.'''),
  ('Edit gallery images in other KodiniTools', ['hand over','remember','collage','image converter','batch','colors','send'],
   '''Images without a price can be opened directly in other KodiniTools: Collage Maker, Image Converter, Batch Editor or Color Extractor.
For several images, click “Remember for several images” in the large view. Send the remembered images together to a tool; up to 20 images per hand-over.
- Images for sale cannot be handed over to other tools.
- “The browser does not allow the hand-over”: your browser blocks storage, for example in private mode.
- “The images are too large together”: select fewer images.'''),
  prov(G, f'{GL[0]}:134-136,160-193', GL[1], 'src/lib/toolHandoff.ts:74,105'))
 + sec('bildergalerie', 'ueberblick', 'lizenz', '/bildergalerie/',
  ('Bildergalerie: Was darf ich mit den Bildern tun?', ['lizenz','nutzung','kommerziell','rechte','weitergeben','agb'],
   '''- Bilder ohne Preis sind nur zur Ansicht. Herunterladen können Besucher nur Bilder mit Preis, nach dem Kauf.
- Gekaufte Bilder: private und kommerzielle Nutzung ist erlaubt, auch verändert. Die Bilddatei darf nicht weitergegeben oder weiterverkauft werden. Es gelten die AGB der Bildergalerie.
- Käufer sehen vor dem Kauf eine Vorschau mit Wasserzeichen; das Original gibt es nach der Zahlung.
- Verkauft werden Bilder im Format JPEG, PNG oder WebP.
AGB, Widerrufsbelehrung, Impressum und Datenschutz finden Sie im Fußbereich der Galerie.'''),
  ('Gallery: what may I do with the images?', ['license','usage','commercial','rights','pass on','terms'],
   '''- Images without a price are view-only. Visitors can only download images with a price, after buying them.
- Purchased images: private and commercial use is allowed, also modified. The image file may not be passed on or resold. The gallery’s terms apply.
- Before buying you see a watermarked preview; you get the original after payment.
- Images are sold as JPEG, PNG or WebP.
Terms, withdrawal policy, imprint and privacy policy are linked in the gallery footer.'''),
  prov(G, f'{GL[0]}:81,449-466,489-490,527-536', GL[1], 'src/components/ImageViewer.vue:134,1180-1188', 'src/lib/legal.ts:147',
       'backend/api/media.php:65-150')),
 suffix='.extra')

# ---------- Videokonverter ----------
V = 'Videokonverter'
VI = 'frontend/js/i18n.js'
write('videokonverter',
 sec('videokonverter', 'bedienung', 'mehrere-videos', '/videokonverter/app/',
  ('Mehrere Videos nacheinander umwandeln', ['mehrere','gleichzeitig','warteschlange','stapel','qualität','fortschritt','videos'],
   '''Sie können mehrere Videos auf einmal in das Upload-Feld ziehen oder auswählen. Jedes Video erscheint als eigener Eintrag in der „Konvertierungswarteschlange“:
- Für jeden Eintrag wählen Sie „Format:“ und „Qualität:“ (Niedrig, Mittel, Hoch oder Ultra) getrennt. Eine höhere Stufe ergibt ein besseres Bild und eine größere Datei.
- Der Status zeigt den Ablauf: „Hochladen…“ mit Prozentangabe, „Bereit zur Konvertierung“, „Konvertierung…“ mit Fortschritt und schließlich „Fertig“.
- Mit „Herunterladen“ speichern Sie das Ergebnis; danach verschwindet der Eintrag aus der Liste. Mit „Entfernen“ nehmen Sie ein Video aus der Liste.'''),
  ('Convert several videos one after another', ['several','simultaneously','at once','queue','batch','quality','progress','videos'],
   '''You can drag several videos into the upload area at once or select them. Each video appears as its own entry in the “Conversion Queue”:
- For each entry you choose “Format:” and “Quality:” (Low, Medium, High or Ultra) separately. A higher level gives a better picture and a larger file.
- The status shows the progress: “Uploading...” with a percentage, “Ready to convert”, “Converting...” with progress and finally “Completed”.
- “Download” saves the result; the entry then disappears from the list. “Remove” takes a video off the list.'''),
  prov(V, f'{VI}:30-56', 'frontend/js/converter.js:340-375,480-540', 'frontend/app/index.html:101'))
 + sec('videokonverter', 'fehler', 'meldungen', '/videokonverter/app/',
  ('Fehlermeldungen im Videokonverter', ['fehler','zu groß','upload','fehlgeschlagen','getrennt','keine videodatei'],
   '''- „Keine Videodatei“: Die Datei hat kein unterstütztes Videoformat (MP4, WebM, AVI, MOV, MKV, FLV, WMV oder TS).
- „Datei zu groß. Max: 5 GB“: Das Video überschreitet 5 GB.
- „Upload fehlgeschlagen“ oder „Upload abgebrochen“: Die Übertragung wurde unterbrochen. Prüfen Sie die Internetverbindung und laden Sie das Video erneut hoch.
- „Konvertierung fehlgeschlagen“: Die Datei ist möglicherweise beschädigt oder enthält ein ungewöhnliches Format. Versuchen Sie ein anderes Zielformat oder eine andere Quelldatei.
- „Download fehlgeschlagen“: Laden Sie das Ergebnis erneut herunter. Nicht heruntergeladene Ergebnisse werden nach 15 Minuten gelöscht.
- „Getrennt“: Die Live-Verbindung für die Fortschrittsanzeige ist unterbrochen. Laden Sie die Seite neu.
- Pro 15 Minuten sind höchstens 10 Uploads, 20 Umwandlungen und 30 Downloads möglich. Danach warten Sie kurz und versuchen es erneut.'''),
  ('Error messages in the Video Converter', ['error','too large','upload','failed','disconnected','not a video'],
   '''- “Not a video file”: the file is not in a supported video format (MP4, WebM, AVI, MOV, MKV, FLV, WMV or TS).
- “File too large. Max: 5 GB”: the video is larger than 5 GB.
- “Upload failed” or “Upload aborted”: the transfer was interrupted. Check your internet connection and upload the video again.
- “Conversion failed”: the file may be damaged or use an unusual format. Try another target format or another source file.
- “Download failed”: download the result again. Results that are not downloaded are deleted after 15 minutes.
- “Disconnected”: the live connection for the progress display was lost. Reload the page.
- Within 15 minutes you can make at most 10 uploads, 20 conversions and 30 downloads. After that, wait a little and try again.'''),
  prov(V, f'{VI}:31-62', 'backend/src/config.ts:10-50', 'backend/src/routes/convert.ts'),
  facts=('videokonverter.max_gb', 'videokonverter.cleanup_min')),
 suffix='.extra')

# ---------- MP3-Konverter ----------
M = 'MP3-Konverter'
ML = ('src/locales/de.json', 'src/locales/en.json')
write('mp3-konverter',
 sec('mp3-konverter', 'bedienung', 'funktionen', '/mp3konverter/app/',
  ('Funktionen des MP3-Konverters', ['funktionen','mehrere dateien','einfügen','tastenkürzel','abbrechen','vorhören','speichern'],
   '''- Mehrere Dateien: Wählen Sie mehrere Audiodateien auf einmal aus, ziehen Sie sie in das Feld oder fügen Sie sie mit Strg+V aus der Zwischenablage ein.
- Vorhören: Die ausgewählten Dateien stehen in der „Playliste“ und lassen sich vor der Umwandlung abspielen.
- Ausgabe: „Audio-Codec:“ MP3 oder AAC, „Bitrate:“ 128, 192, 256 oder 320 kbps.
- Tastenkürzel: Strg+O wählt Dateien aus, Enter startet die Umwandlung, Esc leert die Liste.
- „Abbrechen“ stoppt eine laufende Umwandlung; bereits fertige Dateien bleiben erhalten.
- „Speichern“ öffnet, wo der Browser es unterstützt, einen Dialog für Dateiname und Speicherort; sonst landet die Datei im Download-Ordner. Danach wird das Ergebnis vom Server gelöscht. Nicht benötigte Ergebnisse können Sie verwerfen.'''),
  ('MP3 Converter features', ['features','several files','paste','shortcuts','cancel','preview','save'],
   '''- Several files: select several audio files at once, drag them into the area or paste them from the clipboard with Ctrl+V.
- Preview: the selected files are listed in the “Playlist” and can be played before converting.
- Output: “Audio Codec:” MP3 or AAC, “Bitrate:” 128, 192, 256 or 320 kbps.
- Shortcuts: Ctrl+O selects files, Enter starts the conversion, Esc clears the list.
- “Cancel” stops a running conversion; files that are already done are kept.
- “Save” opens a dialog for file name and location where the browser supports it; otherwise the file goes to your download folder. The result is then deleted from the server. You can discard results you do not need.'''),
  prov(M, f'{ML[0]}', ML[1], 'src/views/ConverterView.vue:188-218', 'src/stores/converter.js:395-430'))
 + sec('mp3-konverter', 'fehler', 'meldungen', '/mp3konverter/app/',
  ('Fehlermeldungen im MP3-Konverter', ['fehler','ungültig','konvertierung','abgebrochen','zu groß'],
   '''- „Bitte wählen Sie gültige Audiodateien aus“: Die Datei ist keine Audiodatei. Möglich sind z. B. MP3, WAV, OGG, M4A, FLAC, AAC und WMA.
- „Fehler bei der Konvertierung: …“: Die Datei ist möglicherweise beschädigt, größer als 100 MB oder die Umwandlung dauerte zu lange. Versuchen Sie es mit „Erneut versuchen“ oder mit einer anderen Datei.
- „Konvertierung abgebrochen“: Sie haben „Abbrechen“ gewählt. Bereits umgewandelte Dateien stehen weiter unter „Konvertierte Dateien“.'''),
  ('Error messages in the MP3 Converter', ['error','invalid','conversion','cancelled','too large'],
   '''- “Please select valid audio files”: the file is not an audio file. Supported are, for example, MP3, WAV, OGG, M4A, FLAC, AAC and WMA.
- “Conversion failed: …”: the file may be damaged, larger than 100 MB, or the conversion took too long. Use “Retry” or try another file.
- “Conversion cancelled”: you chose “Cancel”. Files that were already converted remain under “Converted Files”.'''),
  prov(M, ML[0], ML[1], 'backend/server.js:40-55,236-242'),
  facts=('mp3-konverter.ui_limit',)),
 suffix='.extra')
