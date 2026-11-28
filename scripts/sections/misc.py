from _lib import sec, write, prov

# ---------- Bildkonverter ----------
B = 'Bildkonverter'
write('bildkonverter',
 sec('bildkonverter','bedienung','umwandeln','/bildkonverter/',
  ('Ein Bild in ein anderes Format umwandeln', ['bild','umwandeln','konvertieren','jpg','png','webp','avif','herunterladen'],
   '''1. Öffnen Sie den Bildkonverter und klicken Sie auf „Bild auswählen“ oder ziehen Sie das Bild in das Feld.
2. Wählen Sie das gewünschte Zielformat und die Qualitätsstufe.
3. Klicken Sie auf „Herunterladen“.
Für viele Bilder auf einmal nutzen Sie „Mehrere Bilder konvertieren“.'''),
  ('Convert an image to another format', ['image','convert','jpg','png','webp','avif','download'],
   '''1. Open the Image Converter and click “Choose image” or drop the image onto the area.
2. Choose the target format and the quality level.
3. Click “Download”.
For many images at once, use “Convert multiple images”.'''),
  prov(B,'src/i18n/de.ts:31-33,215-256','src/i18n/en.ts:32,219'))
 + sec('bildkonverter','technik','verarbeitung','/bildkonverter/',
  ('Bildkonverter: Welche Formate werden hochgeladen?', ['upload','server','browser','heic','tiff','raw','datenschutz','größe','limit'],
   '''Der Bildkonverter arbeitet gemischt:
- Im Browser, ohne Upload: Öffnen von JPEG, PNG, WebP, GIF, BMP und SVG sowie Speichern als JPEG, PNG, WebP, AVIF, BMP oder PDF.
- Auf dem KodiniTools-Server: Öffnen von TIFF, HEIC/HEIF und Kamera-RAW-Formaten (zum Beispiel CR2, CR3, NEF, ARW, DNG, RAF, ORF, RW2, PEF), weil der Browser sie nicht selbst lesen kann, sowie Speichern als TIFF, HEIF, GIF oder SVG.
Für die Server-Schritte wird das Bild hochgeladen (bis 300 MB). Es wird nur während der Umwandlung verarbeitet und danach sofort gelöscht, nicht gespeichert.'''),
  ('Image Converter: which formats are uploaded?', ['upload','server','browser','heic','tiff','raw','privacy','size','limit'],
   '''The Image Converter works in two ways:
- In the browser, without an upload: opening JPEG, PNG, WebP, GIF, BMP and SVG, and saving as JPEG, PNG, WebP, AVIF, BMP or PDF.
- On the KodiniTools server: opening TIFF, HEIC/HEIF and camera RAW formats (for example CR2, CR3, NEF, ARW, DNG, RAF, ORF, RW2, PEF), because the browser cannot read them itself, and saving as TIFF, HEIF, GIF or SVG.
For the server steps the image is uploaded (up to 300 MB). It is only processed during the conversion and deleted right afterwards, not stored.'''),
  prov(B,'backend-deploy/routes/convert.js:11-13,153,222','src/utils/fileUtils.ts:23,37,60-63','src/utils/formatInfo.ts:69-118','src/utils/exportUtils.ts:339,362,384,476'),
  facts=['bildkonverter.server_max_mb'])
)

# ---------- Batch Bildbearbeitung ----------
Ba = 'Bilder-Batchbearbeitung'
write('bilder-batchbearbeitung',
 sec('bilder-batchbearbeitung','bedienung','exportieren','/bilderseriebearbeiten/app',
  ('Viele Bilder auf einmal bearbeiten und speichern', ['viele bilder','batch','wasserzeichen','umbenennen','pdf','zip','speichern'],
   '''1. Öffnen Sie die Batch Bildbearbeitung und laden Sie Ihre Bilder per Klick, Drag & Drop oder als ZIP-Archiv.
2. Bearbeiten Sie die Bilder, zum Beispiel mit Filtern, Größenänderung, Wasserzeichen oder Massen-Umbenennen.
3. Wählen Sie die Bilder aus und exportieren Sie über die Export-Leiste:
   - „Speichern…“: bearbeitete Bilder als PNG, JPG oder WebP.
   - „PDF (Auswahl)“ oder „PDF (alle Bilder)“.
   - „SVG“: Vektorisierung.
   - „ZIP“: Achtung, das ZIP enthält die Originale der Auswahl, nicht die bearbeiteten Bilder.'''),
  ('Edit and save many images at once', ['many images','batch','watermark','rename','pdf','zip','save'],
   '''1. Open the Batch Image Editor and load your images by clicking, drag and drop or as a ZIP archive.
2. Edit the images, for example with filters, resizing, watermarks or bulk renaming.
3. Select the images and export via the export bar:
   - “Save As…”: processed images as PNG, JPG or WebP.
   - “PDF (selection)” or “PDF (all images)”.
   - “SVG”: vectorization.
   - “ZIP”: note that the ZIP contains the originals of the selection, not the processed images.'''),
  prov(Ba,'src/locales/de.json:355-366','src/locales/en.json:174-185','src/components/ExportSettingsModal.vue:417-419'))
 + sec('bilder-batchbearbeitung','technik','verarbeitung','/bilderseriebearbeiten/',
  ('Batch Bildbearbeitung: Upload und Grenzen', ['upload','browser','server','svg','zip','limit','2000','datenschutz'],
   '''Die Bearbeitung läuft vollständig in Ihrem Browser. Nur der SVG-Export (Vektorisierung) findet auf dem KodiniTools-Server statt; dafür wird das jeweilige Bild hochgeladen (bis 20 MB pro Bild) und direkt danach gelöscht.
Beim ZIP-Import sind bis zu 2.000 Bilder und 1 GB entpackt möglich.'''),
  ('Batch Image Editor: upload and limits', ['upload','browser','server','svg','zip','limit','2000','privacy'],
   '''Editing runs entirely in your browser. Only the SVG export (vectorization) takes place on the KodiniTools server; the image is uploaded for this (up to 20 MB per image) and deleted right afterwards.
A ZIP import can hold up to 2,000 images and 1 GB unpacked.'''),
  prov(Ba,'src/lib/features/export-svg.ts:88,172','backend/main.py:47','src/lib/features/import-zip.ts:10-11'),
  facts=['bilder-batchbearbeitung.zip_max_images','bilder-batchbearbeitung.svg_max_mb'])
)

# ---------- Fotocollage ----------
Co = 'Collage-Maker'
write('collage-maker',
 sec('collage-maker','bedienung','erstellen','/collagemaker/editor',
  ('Eine Fotocollage erstellen', ['collage','layout','bilder','pdf','drucken','herunterladen'],
   '''1. Öffnen Sie die Fotocollage und klicken Sie auf „Bilder auswählen“ oder „Ordner auswählen“.
2. Wählen Sie unter „Layout“ eine Anordnung, etwa Freestyle, Grid 2×2, Grid 3×3 oder Magazin, und passen Sie Bilder, Text und Leinwand an.
3. Speichern Sie mit „Herunterladen“ als PNG, JPEG, WebP oder PDF oder drucken Sie mit „Drucken“.
Eigene Vorlagen können Sie im Browser speichern.'''),
  ('Create a photo collage', ['collage','layout','images','pdf','print','download'],
   '''1. Open the Photo Collage and click “Select Images” or “Select Folder”.
2. Choose an arrangement under “Layout”, such as Freestyle, Grid 2×2, Grid 3×3 or Magazine, and adjust images, text and canvas.
3. Save with “Download” as PNG, JPEG, WebP or PDF, or print with “Print”.
You can save your own templates in the browser.'''),
  prov(Co,'src/i18n/de.ts:269-283','src/i18n/en.ts:268-269','src/components/ExportControls.vue:53-57'))
 + sec('collage-maker','technik','verarbeitung','/collagemaker/',
  ('Fotocollage: Upload und Bildgröße', ['upload','browser','größe','50 mb','datenschutz','formate'],
   '''Die Fotocollage läuft vollständig in Ihrem Browser; Ihre Bilder werden nicht hochgeladen.
Pro Bild sind bis zu 50 MB möglich (zum Beispiel PNG, JPG, WebP). Die Leinwand kann 10 bis 8.000 Pixel groß sein.'''),
  ('Photo Collage: upload and image size', ['upload','browser','size','50 mb','privacy','formats'],
   '''The Photo Collage runs entirely in your browser; your images are not uploaded.
Each image can be up to 50 MB (for example PNG, JPG, WebP). The canvas can be 10 to 8,000 pixels.'''),
  prov(Co,'src/components/ImageUploader.vue:90','src/composables/useCanvasSettings.ts:20-21','CONTEXT.md:42'),
  facts=['collage-maker.max_image_mb'])
)

# ---------- Farbextraktor ----------
Ce = 'Kodini-Color-Extractor'
write('color-extractor',
 sec('color-extractor','bedienung','palette','/kodini-color-extractor/app',
  ('Die Farbpalette eines Bildes herausfinden', ['farben','palette','hex','rgb','kopieren','bild'],
   '''1. Öffnen Sie den Kodini Farbextraktor und laden Sie ein Bild hoch, per Klick, Drag & Drop oder mit Strg+V.
2. Stellen Sie die „Anzahl Farben“ ein (1 bis 20). Die Farbpunkte auf dem Bild können Sie verschieben, um andere Farben aufzunehmen.
3. Wählen Sie das „Format“ (zum Beispiel HEX, RGB oder HSL). Ein Klick auf eine Farbe kopiert den Wert.
4. Unter „Export“: „In Zwischenablage kopieren“ für die ganze Palette oder „Als Bild herunterladen“.'''),
  ('Find the colour palette of an image', ['colors','palette','hex','rgb','copy','image'],
   '''1. Open the Kodini Color Extractor and upload an image by clicking, drag and drop or Ctrl+V.
2. Set the “Number of colors” (1 to 20). You can move the color points on the image to pick other colors.
3. Choose the “Format” (for example HEX, RGB or HSL). Clicking a color copies its value.
4. Under “Export”: “Copy to clipboard” for the whole palette or “Download as Image”.'''),
  prov(Ce,'src/i18n/translations.ts:7-18,346-358'))
 + sec('color-extractor','technik','formate','/kodini-color-extractor/',
  ('Farbextraktor: Exportformate und Datenschutz', ['export','css','scss','tailwind','json','upload','browser'],
   '''Der Kodini Farbextraktor läuft vollständig in Ihrem Browser; das Bild wird nicht hochgeladen.
Farbwerte gibt es als HEX, RGB, RGBA, HSL, HSLA, CSS-Variablen, SCSS, Tailwind und Design-Tokens (JSON). Die Palette als Bild speichern Sie als PNG, JPG oder WebP.'''),
  ('Color Extractor: export formats and privacy', ['export','css','scss','tailwind','json','upload','browser'],
   '''The Kodini Color Extractor runs entirely in your browser; the image is not uploaded.
Color values are available as HEX, RGB, RGBA, HSL, HSLA, CSS variables, SCSS, Tailwind and design tokens (JSON). You can save the palette as an image in PNG, JPG or WebP.'''),
  prov(Ce,'src/lib/core/paletteExport.ts','CONTEXT.md:135-138'))
)

# ---------- Favicon-Generator ----------
F = 'Favicon-Tool'
write('favicon-tool',
 sec('favicon-tool','bedienung','paket','/favicon-tool/app',
  ('Ein Favicon für eine Website erstellen', ['favicon','ico','website','paket','zip','apple touch','manifest'],
   '''1. Öffnen Sie den Favicon-Generator und klicken Sie auf „Datei auswählen oder hierher ziehen“ (PNG, JPG, WebP, GIF, BMP oder SVG). Auch Text oder ein Emoji ist möglich.
2. Wählen Sie, wie das Bild eingepasst wird: „Transparent auffüllen“ oder „Mittig zuschneiden“. Optional: Hintergrundfarbe, Innenabstand, Eckenradius, App-Name und Theme-Farbe.
3. Klicken Sie auf „Paket herunterladen (ZIP)“. Das Paket enthält favicon.ico, PNG-Icons, das Apple-Touch-Icon (180 px), Android-Icons (192 und 512 px), site.webmanifest und den passenden HTML-Code, den Sie mit „Kopieren“ übernehmen.'''),
  ('Create a favicon for a website', ['favicon','ico','website','package','zip','apple touch','manifest'],
   '''1. Open the Favicon Generator and click “Choose a file or drag it here” (PNG, JPG, WebP, GIF, BMP or SVG). Text or an emoji also works.
2. Choose how the image is fitted: “Pad with transparency” or “Crop to center”. Optional: background color, padding, corner radius, app name and theme color.
3. Click “Download package (ZIP)”. The package contains favicon.ico, PNG icons, the Apple touch icon (180 px), Android icons (192 and 512 px), site.webmanifest and the matching HTML code, which you can take over with “Copy”.'''),
  prov(F,'src/locales/de.ts','src/locales/en.ts','src/lib/constants.ts:1-3'))
 + sec('favicon-tool','technik','verarbeitung','/favicon-tool/',
  ('Favicon-Generator: Wird mein Bild hochgeladen?', ['upload','server','hochgeladen','datenschutz','größe','10 mb','gespeichert'],
   '''Ja. Der Favicon-Generator erstellt die Icons auf dem KodiniTools-Server; Ihr Bild wird dafür hochgeladen.
Es wird nur im Arbeitsspeicher verarbeitet und nicht dauerhaft gespeichert.
Das Bild darf höchstens 10 MB groß sein. Meldung „Zeitüberschreitung – bitte erneut versuchen.“: Die Verarbeitung hat zu lange gedauert; versuchen Sie es erneut, eventuell mit einem kleineren Bild.'''),
  ('Favicon Generator: is my image uploaded?', ['upload','server','uploaded','privacy','size','10 mb','stored'],
   '''Yes. The Favicon Generator creates the icons on the KodiniTools server, so your image is uploaded.
It is processed in memory only and not stored permanently.
The image can be up to 10 MB. “Request timed out – please try again.”: processing took too long; try again, possibly with a smaller image.'''),
  prov(F,'main.py:210-211,292,323','src/stores/favicon.ts:181-203','src/lib/constants.ts:1'),
  facts=['favicon-tool.max_mb'])
)

# ---------- Bildergalerie ----------
Gal = 'Kodini-Bildergalerie'
write('bildergalerie',
 sec('bildergalerie','bedienung','herunterladen-kaufen','/bildergalerie/',
  ('Bilder aus der Bildergalerie ansehen, kaufen und herunterladen', ['galerie','herunterladen','kaufen','lizenz','kostenlos','bild','ansicht'],
   '''1. Öffnen Sie die Bildergalerie und wählen Sie eine Kategorie.
2. Öffnen Sie ein Bild in der Großansicht.
3. Bilder ohne Preis sind nur zur Ansicht; Besucher können sie nicht herunterladen. Sie lassen sich aber an andere KodiniTools übergeben (siehe unten).
4. Bei kostenpflichtigen Bildern klicken Sie auf „Kaufen · {Preis}“, bestätigen den Hinweis zum Widerrufsrecht und bezahlen. Danach laden Sie das Original mit „Original herunterladen“; der Download ist 30 Tage lang und höchstens 20 Mal möglich. Gekaufte Bilder dürfen privat und kommerziell genutzt werden, auch verändert, aber die Bilddatei darf nicht weitergegeben oder weiterverkauft werden.
Bilder ohne Preis lassen sich direkt an Fotocollage, Bildkonverter, Batch Bildbearbeitung oder Farbextraktor übergeben; verkäufliche Bilder nicht.'''),
  ('View, buy and download images from the gallery', ['gallery','download','buy','license','free','image','view only'],
   '''1. Open the gallery and pick a category.
2. Open an image in the large view.
3. Images without a price are view-only; visitors cannot download them. You can, however, hand them over to other KodiniTools (see below).
4. Paid images: click “Buy · {price}”, confirm the note on the right of withdrawal and pay. Afterwards you download the original; downloading is possible for 30 days and up to 20 times. Purchased images may be used privately and commercially, also modified, but the file may not be passed on or resold.
Images without a price can be handed directly to Photo Collage, Image Converter, Batch Image Editor or Color Extractor; images for sale cannot.'''),
  prov(Gal,'src/i18n/locales/de.ts:81,130,449-540','src/i18n/locales/en.ts:450','src/components/ImageViewer.vue:134,1162-1188','src/lib/toolHandoff.ts:105','backend/api/orders.php:8,19-20'),
  facts=['bildergalerie.download_days','bildergalerie.max_downloads'])
 + sec('bildergalerie','technik','zahlung','/bildergalerie/',
  ('Bildergalerie: Probleme beim Kauf', ['kauf','zahlung','bezahlt','download','abgelaufen','abgebrochen'],
   '''- „Die Zahlung ist noch nicht bestätigt“: Das kann einen Moment dauern; laden Sie die Seite gleich noch einmal.
- „Der Kauf wurde abgebrochen. Es wurde nichts berechnet.“
- „Der Download-Zeitraum für diesen Kauf ist abgelaufen.“: Ein Kauf kann 30 Tage lang und höchstens 20 Mal heruntergeladen werden. Wenden Sie sich bitte über das Kontaktformular an uns.
- „Der Verkauf ist gerade nicht möglich.“: Versuchen Sie es später erneut.'''),
  ('Gallery: problems with a purchase', ['purchase','payment','paid','download','expired','cancelled'],
   '''- “The payment has not been confirmed yet.”: this can take a moment; please reload the page shortly.
- “The purchase was cancelled. You have not been charged.”
- “The download period for this purchase has expired.”: a purchase can be downloaded for 30 days and up to 20 times. Please contact us via the contact form.
- “Purchases are not possible right now.”: please try again later.'''),
  prov(Gal,'src/i18n/locales/de.ts:455-500,548','backend/api/orders.php:19-20'),
  facts=['bildergalerie.download_days','bildergalerie.max_downloads'])
)

# ---------- Texteditor ----------
T = 'Text-Editor'
write('text-editor',
 sec('text-editor','bedienung','speichern','/texteditor/app',
  ('Texte im Texteditor öffnen, speichern und exportieren', ['öffnen','speichern','pdf','markdown','txt','html','drucken'],
   '''1. Öffnen Sie den Texteditor. Mit „Öffnen“ laden Sie TXT-, Markdown- oder HTML-Dateien.
2. Schreiben und formatieren Sie Ihren Text; mehrere Dokumente sind in Tabs möglich.
3. Speichern Sie mit „Speichern“ (Strg+S) als TXT, Markdown oder HTML, mit „Als .txt speichern“ oder mit „Als PDF exportieren“. Drucken mit Strg+P.'''),
  ('Open, save and export texts in the Text Editor', ['open','save','pdf','markdown','txt','html','print'],
   '''1. Open the Text Editor. “Open” loads TXT, Markdown or HTML files.
2. Write and format your text; several documents can be open in tabs.
3. Save with “Save” (Ctrl+S) as TXT, Markdown or HTML, with “Save as .txt” or with “Export as PDF”. Print with Ctrl+P.'''),
  prov(T,'src/i18n/messages.ts:237-285','src/components/EditorToolbar.vue:547-561'))
 + sec('text-editor','technik','speicherort','/texteditor/',
  ('Texteditor: Wo werden meine Texte gespeichert?', ['gespeichert','speicherort','browser','verloren','datenschutz','upload'],
   '''Der Texteditor läuft vollständig in Ihrem Browser. Ihre Dokumente werden automatisch im Speicher Ihres Browsers gesichert, nicht auf einem Server.
Wichtig: Löschen Sie Ihre Browserdaten oder wechseln Sie Browser oder Gerät, sind die Dokumente dort nicht vorhanden. Speichern Sie wichtige Texte deshalb zusätzlich als Datei.'''),
  ('Text Editor: where are my texts stored?', ['stored','storage','browser','lost','privacy','upload'],
   '''The Text Editor runs entirely in your browser. Your documents are saved automatically in your browser's storage, not on a server.
Important: if you clear your browser data or switch browser or device, the documents are not available there. Save important texts as a file as well.'''),
  prov(T,'README.md:2-4'))
)

# ---------- PDF-Editor ----------
Pd = 'PDF-EDITOR'
write('pdf-editor',
 sec('pdf-editor','bedienung','abdecken','/pdf-editor/app',
  ('Bereiche in einer PDF abdecken (schwärzen)', ['schwärzen','abdecken','verdecken','zensieren','unkenntlich','weiß','schwarz'],
   '''1. Öffnen Sie den PDF-Editor und klicken Sie auf „PDF öffnen“ (oder Strg+O).
2. Wählen Sie das Werkzeug „Abdecken“ (Taste A).
3. Wählen Sie die „Abdeckfarbe“: „Weiß“ oder „Schwarz“.
4. Ziehen Sie mit der Maus einen Rahmen über den Bereich, der verdeckt werden soll.
5. Klicken Sie auf „Exportieren“ (Strg+S) und wählen Sie „Alle Seiten“, „Nur markierte Seiten“ oder „Nur aktuelle Seite“.
Wichtig: „Abdecken“ wirkt nur optisch. Der Inhalt darunter bleibt in der PDF auslesbar, etwa durch Kopieren oder Text-Suche. Für vertrauliche Daten ist das kein sicheres Schwärzen.'''),
  ('Cover (black out) areas in a PDF', ['redact','black out','cover','hide','censor','white','black'],
   '''1. Open the PDF Editor and click “Open PDF” (or Ctrl+O).
2. Select the “Cover” tool (key A).
3. Pick the “Cover colour”: “White” or “Black”.
4. Drag a box over the area you want to hide.
5. Click “Export” (Ctrl+S) and choose “All pages”, “Marked pages only” or “Current page only”.
Important: “Cover” works visually only. The content underneath stays readable in the PDF, for example by copying or text search. It is not a secure redaction for confidential data.'''),
  prov(Pd,'src/i18n/locales/de.ts:93,136-140,157-158,170-171,180-184','src/i18n/locales/en.ts:89,131-135,152,165-166,175-179'))
 + sec('pdf-editor','bedienung','zusammenfuegen','/pdf-editor/app',
  ('Mehrere PDFs zusammenfügen und Seiten ordnen', ['zusammenfügen','mergen','seiten','drehen','löschen','sortieren','scan'],
   '''1. Klicken Sie auf „PDF öffnen“ und wählen Sie mehrere PDF-Dateien gleichzeitig aus, oder fügen Sie später weitere mit „PDF hinzufügen“ an.
2. Ordnen Sie die Seiten in der Seitenleiste per Ziehen; Seiten können Sie auch drehen und löschen.
3. Fotos oder Scans (JPEG, PNG, WebP, GIF) fügen Sie mit „Scan / Foto“ als A4-Seite ein.
4. Klicken Sie auf „Exportieren“, um die neue PDF zu speichern.'''),
  ('Merge several PDFs and arrange pages', ['merge','combine','pages','rotate','delete','reorder','scan'],
   '''1. Click “Open PDF” and select several PDF files at once, or add more later.
2. Arrange the pages in the sidebar by dragging; you can also rotate and delete pages.
3. Add photos or scans (JPEG, PNG, WebP, GIF) as an A4 page via the scan/photo button.
4. Click “Export” to save the new PDF.'''),
  prov(Pd,'src/i18n/locales/de.ts:93-97,241','src/i18n/locales/en.ts:89','README.md:1-30'))
 + sec('pdf-editor','technik','verarbeitung','/pdf-editor/',
  ('Wird meine PDF hochgeladen? Größenlimits', ['upload','hochgeladen','server','browser','datenschutz','sicher','größe','limit','100 mb'],
   '''Nein. Der PDF-Editor arbeitet vollständig in Ihrem Browser. Ihre PDFs, Bilder und Signaturen werden nicht auf einen Server hochgeladen. Auch „Teilen“ nutzt nur das Teilen-Menü Ihres Geräts, ohne Upload.
Limits: PDF-Dateien bis 100 MB, Bilder bis 20 MB, Signatur-Bilder bis 5 MB.'''),
  ('Is my PDF uploaded? Size limits', ['upload','uploaded','server','browser','privacy','safe','size','limit','100 mb'],
   '''No. The PDF Editor runs entirely in your browser. Your PDFs, images and signatures are not uploaded to a server. “Share” only uses your device's share menu, without an upload.
Limits: PDF files up to 100 MB, images up to 20 MB, signature images up to 5 MB.'''),
  prov(Pd,'README.md:1-30','src/i18n/locales/de.ts:155-156','src/stores/document.ts:29','src/lib/image.ts:4','src/components/SignatureDialog.vue:9'),
  facts=['pdf-editor.max_pdf_mb','pdf-editor.max_image_mb','pdf-editor.max_signature_mb'])
)

# ---------- Startseite ----------
H = 'Kodinitools-Home'
write('startseite',
 sec('startseite','ueberblick','kodinitools','/',
  ('Was ist KodiniTools?', ['kodinitools','tools','kostenlos','anmeldung','konto','übersicht'],
   '''KodiniTools bietet kostenlose Online-Werkzeuge für Audio, Bilder, Video und Texte, ohne Installation und ohne Benutzerkonto. Dazu gehören zum Beispiel Audio-Konverter, Audio-Schneider, Equalizer, Bildkonverter, Fotocollage, PDF-Editor und Texteditor.
Viele Tools arbeiten direkt in Ihrem Browser. Einige verarbeiten Dateien auf dem KodiniTools-Server; welches Tool was tut, erkläre ich Ihnen gern für das jeweilige Tool.
Alle Tools finden Sie in der Übersicht auf der Startseite.'''),
  ('What is KodiniTools?', ['kodinitools','tools','free','sign up','account','overview'],
   '''KodiniTools offers free online tools for audio, images, video and text, with no installation and no user account. They include, for example, the Audio Converter, Audio Cutter, equalizers, Image Converter, Photo Collage, PDF Editor and Text Editor.
Many tools work right in your browser. Some process files on the KodiniTools server; I can explain for each tool what happens where.
You will find all tools in the overview on the home page.'''),
  prov(H,'src/locales/de.json','src/locales/en.json','src/content/toolCatalog.ts'))
 + sec('startseite','technik','browser-oder-server','/',
  ('Welche Tools arbeiten im Browser, welche auf dem Server?', ['browser','server','upload','datenschutz','hochgeladen','lokal','laufen','läuft','verarbeitung','verarbeitet','alle tools','übersicht'],
   '''Nur im Browser, ohne Upload: Audio-Normalizer, 19-Band EQ Pro, Interaktiver Audio-Equalizer, Wiedergabelisten-Generator, Musikplayer, Alarmtool, Fotocollage, Kodini Farbextraktor, Texteditor und PDF-Editor.
Teils Browser, teils Server: Audio-Konverter (ab 20 MB Server), Audio-Schneider (Server-Modus nur für manche Formate), Audio-Visualizer (MP4-, GIF- und HQ-Export), Bildkonverter (Öffnen von TIFF, HEIC und RAW, Speichern als TIFF, HEIF, GIF und SVG) und Batch Bildbearbeitung (nur SVG-Export).
Auf dem Server: MP3-Konverter, Wiedergabelisten-Konverter, Videokonverter und Favicon-Generator. Der Moderne Musikplayer streamt das KodiniTools Radio vom Server, die Bildergalerie liefert ihre Bilder vom Server.
Hochgeladene Dateien werden nach der Verarbeitung automatisch gelöscht; die genauen Fristen nenne ich Ihnen je Tool.'''),
  ('Which tools work in the browser and which on the server?', ['browser','server','upload','privacy','uploaded','local','run','runs','processing','processed','all tools','overview'],
   '''Browser only, no upload: Audio Normalizer, 19-Band EQ Pro, Interactive Audio Equalizer, Audio Playlist Generator, Music Player, Alarm Tool, Photo Collage, Kodini Color Extractor, Text Editor and PDF Editor.
Partly browser, partly server: Audio Converter (server from 20 MB), Audio Cutter (server mode only for some formats), Audio Visualizer (MP4, GIF and HQ export), Image Converter (opening TIFF, HEIC and RAW, saving as TIFF, HEIF, GIF and SVG) and Batch Image Editor (SVG export only).
On the server: MP3 Converter, Playlist to WebM Converter, Video Converter and Favicon Generator. The Modern Music Player streams KodiniTools Radio from the server, and the gallery serves its images from the server.
Uploaded files are deleted automatically after processing; I can tell you the exact times per tool.'''),
  prov(H,'src/content/toolCatalog.ts','src/locales/de.json'))
)
