"""Text-Manager im Audio-Visualizer (Kodini 2026-11-28). Quelle sind Oberflächentexte und Code des Visualizers.
Schreibt kb/sections/visualizer.extra.json."""
from _lib import sec, write, prov

Vi = 'Visualizer'
URL = '/visualizer/app'
DE, EN = 'src/lib/i18n/de.ts:1849-2142', 'src/lib/i18n/en.ts:1846-2139'
NEW = 'src/composables/useNewTextSettings.ts'
FORM = 'src/components/text-manager/TextNewForm.vue'

S = []

S += sec('visualizer', 'ueberblick', 'text-manager', URL,
 ('Was ist der Text-Manager im Audio-Visualizer?',
  ['text-manager','textmanager','text manager','text','schrift','titel','liedtext','lyrics','beschriftung','öffnen','wo'],
  '''Mit dem Text-Manager legen Sie Texte auf den Canvas des Audio-Visualizers, etwa Titel, Interpret oder Liedzeilen. Die Texte sind Teil des Bildes und erscheinen damit auch in der Aufnahme.
So öffnen Sie ihn: Klicken Sie in der Player-Leiste auf „Text-Manager“. Das Fenster lässt sich am Kopf verschieben und mit dem Kreuz schließen.
Das können Sie dort tun:
- Texte anlegen, auch mehrzeilig, ohne Effekt oder mit Schreibmaschinen-, Fade-, Skalierungs- oder Slide-Effekt.
- Schriftart, Größe, Farbe, Deckkraft, Ausrichtung, Abstände, Kontur, Schatten, Rotation und Position einstellen.
- Im „Text-Verzeichnis“ alle Texte sehen, auswählen und nacheinander abspielen.
- Mehrere Texte gemeinsam bearbeiten und ausrichten.
- Einstellungen „Als Standard speichern“, damit neue Texte gleich so aussehen.
Die Reaktion eines Textes auf die Musik stellen Sie im eigenen Fenster „Audio-Reaktiv (Text)“ in der Player-Leiste ein.'''),
 ('What is the Text Manager in the Audio Visualizer?',
  ['text manager','textmanager','text','font','title','lyrics','caption','open','where'],
  '''With the Text Manager you place texts on the canvas of the Audio Visualizer, for example title, artist or lyric lines. The texts are part of the picture, so they also appear in the recording.
How to open it: click “Text manager” in the player bar. You can drag the window by its header and close it with the cross.
What you can do there:
- Create texts, also multi-line, without effect or with a typewriter, fade, scale or slide effect.
- Set font, size, color, opacity, alignment, spacing, outline, shadow, rotation and position.
- See all texts in the “Text Directory”, select them and play them one after another.
- Edit and align several texts together.
- “Save as default” so that new texts look the same right away.
How a text reacts to the music is set in the separate “Audio reactive (text)” window in the player bar.'''),
 prov(Vi, DE, EN, 'src/components/TextManagerPanel.vue', 'src/components/sticky-player-bar/TextManagerPopover.vue',
      'src/components/sticky-player-bar/PlayerBarControls.vue:264-281'))

S += sec('visualizer', 'bedienung', 'text-hinzufuegen', URL,
 ('Text im Audio-Visualizer hinzufügen',
  ['text hinzufügen','text einfügen','neuer text','text-manager','mehrzeilig','zeilenumbruch','bereichsauswahl','auto-umbruch','tippen','schreiben'],
  '''1. Öffnen Sie in der Player-Leiste den „Text-Manager“ und klicken Sie auf „Neuen Text hinzufügen“.
2. Geben Sie den Text ein. Enter erzeugt eine neue Zeile. Zeilenumbrüche aus eingefügtem Text werden erkannt; die Anzeige „… Zeilen erkannt“ bestätigt das.
3. Stellen Sie unter „Text-Stil“ Schriftart, Größe, Farbe und Ausrichtung ein.
4. Fügen Sie den Text ein:
   - „Ohne Effekt zum Canvas hinzufügen“ setzt den Text ohne Animation.
   - Mit Animation: den Knopf der gewünschten Animation nutzen, zum Beispiel „Mit Schreibmaschinen-Effekt hinzufügen“ oder „Mit Fade-Effekt hinzufügen“.
„Abbrechen“ oder die Esc-Taste schließt das Formular.
Weitere Wege:
- „Mit Bereichsauswahl hinzufügen“: Ziehen Sie zuerst ein Rechteck auf dem Canvas. Der Text wird in diesem Bereich platziert.
- Direkt tippen: Ist auf dem Canvas nichts ausgewählt, legt ein getipptes Zeichen sofort einen neuen Text an und öffnet den Text-Manager zum Weiterschreiben. Ausgenommen sind die Tasten M, R, P, G, ? und die Leertaste, weil sie Kürzel sind.
- „Auto-Umbruch“ erscheint bei einzeiligem Text mit mehr als 60 Zeichen und bricht ihn in Zeilen von höchstens etwa 50 Zeichen um.
Ohne eigene Einstellungen ist ein neuer Text rot (#ff0000), Arial, Größe 48, zentriert und steht in der Mitte des Canvas.'''),
 ('Add text in the Audio Visualizer',
  ['add text','insert text','new text','text manager','multi-line','line break','area selection','auto-wrap','type','write'],
  '''1. Open the “Text manager” in the player bar and click “Add new text”.
2. Enter the text. Enter starts a new line. Line breaks in pasted text are recognized; the note “… lines detected” confirms this.
3. Under “Text Style” set font, size, color and alignment.
4. Add the text:
   - “Add to canvas without effect” places the text without animation.
   - With animation: use the button of the animation you want, for example “Add with typewriter effect” or “Add with fade effect”.
“Cancel” or the Esc key closes the form.
Other ways:
- “Add with area selection”: first drag a rectangle on the canvas. The text is placed in that area.
- Just type: if nothing is selected on the canvas, a typed character immediately creates a new text and opens the Text Manager so you can keep writing. The keys M, R, P, G, ? and the space bar are excluded because they are shortcuts.
- “Auto-wrap” appears for single-line text with more than 60 characters and wraps it into lines of about 50 characters at most.
Without your own settings a new text is red (#ff0000), Arial, size 48, centered and sits in the middle of the canvas.'''),
 prov(Vi, DE, EN, f'{FORM}:85-130,389-413', f'{NEW}:20-100', 'src/lib/keyboard/shortcutRules.ts:42,78-94',
      'src/composables/textManager/useTextEditorWithChar.ts:15-65'))

S += sec('visualizer', 'bedienung', 'text-bearbeiten', URL,
 ('Text bearbeiten, verschieben, duplizieren und löschen',
  ['text bearbeiten','text ändern','text verschieben','text löschen','text duplizieren','kopieren','rückgängig','tastenkürzel','pfeiltasten','entf'],
  '''Klicken Sie auf einen Text im Canvas oder wählen Sie ihn im „Text-Verzeichnis“ des Text-Managers. Darunter erscheinen seine Einstellungen: Text, Position, Abstände und Kontur, Schatten, Rotation und Animationen. Änderungen wirken sofort.
- Verschieben: den Text mit der Maus ziehen oder die Pfeiltasten nutzen; mit Umschalt in großen Schritten.
- Größe ändern: Strg (Mac: Cmd) + Pfeiltasten oder der Regler „Größe“ im Text-Manager.
- Die Kürzel gelten, solange der Cursor nicht in einem Eingabefeld steht.
- Duplizieren: der Knopf „Text duplizieren“ oder Strg+D (Mac: Cmd+D). Die Kopie übernimmt alle Einstellungen. Kopieren und Einfügen: Strg+C und Strg+V.
- Löschen: Entf oder die Rücktaste, oder der Knopf „Text löschen“.
- Auswahl aufheben: Esc.
- Rückgängig: Strg+Z. Wiederholen: Strg+Umschalt+Z oder Strg+Y.
Wichtig: Ein vom Canvas gelöschter Text bleibt mit seinen Einstellungen im „Text-Verzeichnis“ (Kennzeichen „Nicht auf Canvas“). Dort holen Sie ihn mit „Zurück auf den Canvas“ zurück oder entfernen ihn mit „Endgültig aus dem Verzeichnis löschen“.'''),
 ('Edit, move, duplicate and delete text',
  ['edit text','change text','move text','delete text','duplicate text','copy','undo','shortcuts','arrow keys','delete key'],
  '''Click a text on the canvas or select it in the “Text Directory” of the Text Manager. Its settings appear below: text, position, spacing and outline, shadow, rotation and animations. Changes take effect immediately.
- Move: drag the text with the mouse or use the arrow keys; with Shift in large steps.
- Resize: Ctrl (Mac: Cmd) + arrow keys, or the “Size” slider in the Text Manager.
- The shortcuts work as long as the cursor is not in an input field.
- Duplicate: the “Duplicate text” button or Ctrl+D (Mac: Cmd+D). The copy keeps all settings. Copy and paste: Ctrl+C and Ctrl+V.
- Delete: Delete or Backspace, or the “Delete text” button.
- Deselect: Esc.
- Undo: Ctrl+Z. Redo: Ctrl+Shift+Z or Ctrl+Y.
Important: a text deleted from the canvas stays with its settings in the “Text Directory” (badge “Not on canvas”). There you bring it back with “Put back on canvas” or remove it with “Delete permanently from directory”.'''),
 prov(Vi, DE, EN, 'src/components/text-manager/TextEditPanel.vue:1-56', 'src/lib/keyboard/shortcutRules.ts:96-165',
      'src/components/text-manager/TextDirectoryPanel.vue'))

S += sec('visualizer', 'bedienung', 'text-stil', URL,
 ('Schrift, Größe, Farbe und Position eines Textes einstellen',
  ['schriftart','schriftgröße','textfarbe','deckkraft','fett','kursiv','ausrichtung','kontur','schatten','rotation','position','buchstabenabstand','zeilenabstand','font','größe'],
  '''Die Einstellungen finden Sie im Text-Manager beim neuen Text unter „Text-Stil“ und beim ausgewählten Text darunter.
- „Schriftart“: Systemschriften (Arial, Helvetica, Times New Roman, Georgia, Courier New, Verdana, Impact, Comic Sans MS, Trebuchet MS) und die mitgelieferten Schriften unter „Mitgelieferte Schriften“, etwa Satoshi, Supreme, Switzer, GeneralSans, ClashDisplay, Zodiak, Author, Alpino, Chillax, Ranade, Hind, Telma und Tanker. Eigene Schriftdateien lassen sich nicht hochladen.
- „Größe“: 12 bis 200.
- „Automatisch an Canvas anpassen“ mit „Rand-Abstand“ 0 bis 30.
- „Textfarbe“ per Farbwähler oder Hex-Wert, „Deckkraft“ 0 bis 100 %.
- „Stil“: „Fett“ und „Kursiv“. „Ausrichtung“: „Links“, „Mitte“, „Rechts“.
- „Buchstabenabstand“ −20 bis 50, „Zeilenabstand“ 100 bis 300 %.
- „Text-Kontur“ mit „Konturfarbe“ und „Konturstärke“ 1 bis 100.
- „Schatten“: „Schattenfarbe“, „Schatten-Unschärfe“ 0 bis 50, „Schatten X“ und „Schatten Y“ je −50 bis 50.
- Rotation: −180 bis 180 Grad.
- „Position“: Regler für X und Y, Felder in Pixeln und die „Schnellauswahl“ mit neun Stellen von „Oben Links“ über „Zentrum“ bis „Unten Rechts“. Mit „Bereich auf Canvas markieren“ legen Sie die Stelle durch ein gezogenes Rechteck fest.'''),
 ('Set font, size, color and position of a text',
  ['font','font size','text color','opacity','bold','italic','alignment','outline','shadow','rotation','position','letter spacing','line height'],
  '''You find the settings in the Text Manager under “Text Style” for a new text and below a selected text.
- “Font”: system fonts (Arial, Helvetica, Times New Roman, Georgia, Courier New, Verdana, Impact, Comic Sans MS, Trebuchet MS) and the bundled fonts under “Included fonts”, such as Satoshi, Supreme, Switzer, GeneralSans, ClashDisplay, Zodiak, Author, Alpino, Chillax, Ranade, Hind, Telma and Tanker. You cannot upload your own font files.
- “Size”: 12 to 200.
- “Auto-fit to canvas” with “Edge padding” 0 to 30.
- “Text Color” by color picker or hex value, “Opacity” 0 to 100 %.
- “Style”: “Bold” and “Italic”. “Alignment”: “Left”, “Center”, “Right”.
- “Letter spacing” −20 to 50, “Line height” 100 to 300 %.
- “Text outline” with “Outline Color” and “Outline Width” 1 to 100.
- “Shadow”: “Shadow Color”, “Shadow Blur” 0 to 50, “Shadow X” and “Shadow Y” each −50 to 50.
- Rotation: −180 to 180 degrees.
- “Position”: sliders for X and Y, pixel fields and the “Quick select” with nine spots from “Top left” through “Center” to “Bottom right”. With “Mark area on canvas” you set the place by dragging a rectangle.'''),
 prov(Vi, DE, EN, 'src/composables/useTextFonts.ts', 'src/lib/fonts.ts', 'src/components/text-manager/text-edit',
      'src/components/text-manager/text-new-form'))

S += sec('visualizer', 'bedienung', 'text-animationen', URL,
 ('Text-Animationen: Schreibmaschine, Fade, Skalierung und Slide',
  ['text-animation','animation','wie lange','maximal','angezeigt','sekunden','schreibmaschine','typewriter','fade','einblenden','ausblenden','skalierung','zoom','slide','anzeigedauer','loop','cursor','permanent'],
  '''Ein Text kann vier Animationen bekommen. Beim neuen Text wählen Sie sie über den Knopf „Mit … hinzufügen“, beim ausgewählten Text im Bereich „Text-Animation“.
- „Schreibmaschinen-Effekt“: „Geschwindigkeit“ 10 bis 200 ms je Buchstabe (Standard 50; niedrig = schneller), „Start-Verzögerung“, „Blinkender Cursor anzeigen“ mit vier Cursor-Zeichen.
- „Einblend-Effekt (Fade)“: „Einblenden“, „Ausblenden“ oder „Ein- und Ausblenden“.
- „Skalierungs-Effekt (Scale)“: „Reinzoomen“, „Rauszoomen“ oder „Rein und Raus“, „Start-Größe“ und „End-Größe“ von 0 bis 300 % (100 % = normal).
- „Hereingleit-Effekt (Slide)“: von links, rechts, oben oder unten; „Distanz“ 10 bis 1000 (100 % = vom Rand des Canvas).
Für Fade, Skalierung und Slide gilt: „Dauer“ 100 bis 20 000 ms (Standard 1000), „Start-Verzögerung“ bis 20 000 ms und der Verlauf „Linear“, „Ease“, „Ease In“ oder „Ease Out“.
Für alle Animationen:
- „Permanent anzeigen“ ist eingeschaltet; der Text bleibt dann stehen. Schalten Sie es aus, legt „Anzeigedauer“ fest, wie lange er sichtbar bleibt: 500 bis 120 000 ms, also höchstens 2 Minuten (Standard 5000 ms).
- „Animation wiederholen (Loop)“ mit „Pause zwischen Wiederholungen“ (Standard 1000 ms).
- „Neustart“ beziehungsweise „Animation neu starten“ im Text-Verzeichnis spielt die Animation erneut ab.'''),
 ('Text animations: typewriter, fade, scale and slide',
  ['text animation','animation','typewriter','fade','fade in','fade out','scale','zoom','slide','display duration','loop','cursor','permanent'],
  '''A text can have four animations. For a new text you choose them with the “Add with …” button, for a selected text in the “Text animation” area.
- “Typewriter Effect”: “Speed” 10 to 200 ms per character (default 50; low = faster), “Start Delay”, “Show blinking cursor” with four cursor characters.
- “Fade Effect”: “Fade In”, “Fade Out” or “Fade In and Out”.
- “Scale Effect”: “Zoom In”, “Zoom Out” or “Zoom In and Out”, “Start Size” and “End Size” from 0 to 300 % (100 % = normal).
- “Slide Effect”: from left, right, top or bottom; “Distance” 10 to 1000 (100 % = from the canvas edge).
For fade, scale and slide: “Duration” 100 to 20,000 ms (default 1000), “Start Delay” up to 20,000 ms and the curve “Linear”, “Ease”, “Ease In” or “Ease Out”.
For all animations:
- “Display permanently” is switched on; the text then stays. If you switch it off, “Display Duration” sets how long it remains visible: 500 to 120,000 ms, so 2 minutes at most (default 5000 ms).
- “Repeat animation (Loop)” with “Pause between repetitions” (default 1000 ms).
- “Restart”, or “Restart animation” in the Text Directory, plays the animation again.'''),
 prov(Vi, DE, EN, f'{NEW}:40-95', 'src/components/text-manager/text-animations', 'src/lib/displayDuration.ts'))

S += sec('visualizer', 'bedienung', 'text-verzeichnis', URL,
 ('Text-Verzeichnis: alle Texte verwalten und nacheinander abspielen',
  ['text-verzeichnis','verzeichnis','textliste','alle texte','nacheinander','abspielen','reihenfolge','globale anzeigedauer','ausgeblendet','nicht auf canvas','wiedergabe'],
  '''Das „Text-Verzeichnis“ im Text-Manager listet alle Texte, auch ausgeblendete (Kennzeichen „Ausgeblendet“) und vom Canvas gelöschte („Nicht auf Canvas“). Ein Klick auf einen Eintrag wählt den Text aus.
Je Eintrag gibt es:
- „Animation neu starten“.
- „Zurück auf den Canvas“ für Texte, die nicht mehr auf dem Canvas liegen.
- „Endgültig aus dem Verzeichnis löschen“. Erst damit ist der Text samt Einstellungen entfernt, auch aus dem Beat-Marker.
Alle Texte der Reihe nach zeigen:
1. Klicken Sie auf „Alle Texte nacheinander abspielen“. Es ist jeweils nur der aktuelle Text sichtbar; Texte, die nicht auf dem Canvas liegen, werden übersprungen.
2. Jeder Text bleibt so lange stehen, wie seine Animation und seine „Anzeigedauer“ vorgeben; ein Text ohne Animation etwa 4 Sekunden.
3. Mit „Globale Anzeigedauer“ gilt stattdessen für jeden Text dieselbe Dauer, einstellbar von 500 bis 120 000 ms.
4. „Wiedergabe stoppen“ beendet den Ablauf; danach sind die Texte wieder wie vorher sichtbar.'''),
 ('Text Directory: manage all texts and play them in sequence',
  ['text directory','directory','text list','all texts','in sequence','play','order','global display duration','hidden','not on canvas','playback'],
  '''The “Text Directory” in the Text Manager lists all texts, including hidden ones (badge “Hidden”) and those deleted from the canvas (“Not on canvas”). Clicking an entry selects the text.
Each entry offers:
- “Restart animation”.
- “Put back on canvas” for texts that are no longer on the canvas.
- “Delete permanently from directory”. Only this removes the text with its settings, also from the beat marker.
Show all texts one after another:
1. Click “Play all texts in sequence”. Only the current text is visible at a time; texts that are not on the canvas are skipped.
2. Each text stays as long as its animation and its “Display Duration” specify; a text without animation about 4 seconds.
3. With “Global display duration” the same duration applies to every text instead, adjustable from 500 to 120,000 ms.
4. “Stop playback” ends the run; afterwards the texts are visible as before.'''),
 prov(Vi, DE, EN, 'src/components/text-manager/TextDirectoryPanel.vue', 'src/composables/textManager/useTextSequence.ts:7-95',
      'src/lib/textSequenceSettings.ts'))

S += sec('visualizer', 'bedienung', 'text-mehrfachauswahl', URL,
 ('Texte gemeinsam bearbeiten und ausrichten (Mehrfachauswahl)',
  ['texte ausrichten','mehrfachauswahl','alle texte','ausrichten','zentrieren','gleichzeitig','shift','umschalt','alle löschen','gemeinsam'],
  '''1. Klicken Sie den ersten Text an und fügen Sie weitere mit Umschalt+Klick hinzu. „Alle“ wählt sämtliche Texte, „Auswahl aufheben“ löst die Auswahl.
2. Der Text-Manager zeigt „… Texte ausgewählt“. Ziehen bewegt alle ausgewählten Texte gemeinsam.
3. Unter „Stil für alle“ setzen Sie „Farbe“, „Schriftgröße“ (4 bis 400), „Deckkraft“ und „Schriftart“ mit „Anwenden“ für alle.
4. Unter „Position (alle)“ richten Sie aus: „Linksbündig“, „Horizontal zentrieren“, „Rechtsbündig“, „Oben ausrichten“, „Vertikal zentrieren“, „Unten ausrichten“. Die Pfeile verschieben alle in kleinen Schritten.
5. „Audio-Einstellungen kopieren“ überträgt die Audio-Reaktiv-Einstellungen des aktiven Textes auf die übrigen.
6. „Alle … löschen“ entfernt die ausgewählten Texte.'''),
 ('Edit and align several texts at once',
  ['multiple texts','multi-select','all texts','align','center','at once','shift','delete all','together'],
  '''1. Click the first text and add more with Shift+click. “All” selects every text, “Clear selection” removes the selection.
2. The Text Manager shows “… texts selected”. Dragging moves all selected texts together.
3. Under “Style for all” set “Color”, “Font size” (4 to 400), “Opacity” and “Font” for all with “Apply”.
4. Under “Position (all)” you align: “Align left”, “Center horizontally”, “Align right”, “Align top”, “Center vertically”, “Align bottom”. The arrows nudge all in small steps.
5. “Copy audio settings” copies the audio reactive settings of the active text to the others.
6. “Delete all …” removes the selected texts.'''),
 prov(Vi, f'{DE.split(":")[0]}:2020-2050', EN, 'src/components/text-manager/TextMultiEditPanel.vue'))

S += sec('visualizer', 'bedienung', 'text-audio-reaktiv', URL,
 ('Text auf die Musik reagieren lassen (Audio-Reaktiv)',
  ['audio-reaktiv','audioreaktiv','text reagiert','musik','bass','beat','pulsieren','leuchten','wackeln','strobe','glitch','effekte','preset','takt'],
  '''1. Wählen Sie einen Text aus und öffnen Sie in der Player-Leiste „Audio-Reaktiv (Text)“. Ohne ausgewählten Text erscheint der Hinweis „Bitte wählen Sie zuerst einen Text aus“.
2. „Audio-Quelle“: „Bass (Kick/Drums)“, „Mid (Vocals/Melodie)“, „Treble (Hi-Hats/Höhen)“, „Volume (Gesamt)“, „Dynamisch (Auto-Blend)“ oder eine Onset-Variante, die auf Beats anspricht.
3. Schalten Sie unter „Effekte auswählen“ einen oder mehrere Effekte ein: Farbrotation, Helligkeit, Pulsieren, Leuchten, Wackeln, Hüpfen, Pendeln, Blinken, Verzerrung, Strobe, RGB-Glitch, 3D-Perspektive, Welle, Rotation, Elastic und Beat-Puls. Mehrere Effekte lassen sich kombinieren.
4. Feinabstimmung: „Glättung“ (niedrig = schnelle Reaktion), dazu unter „Erweiterte Einstellungen“ „Schwellenwert“ (ignoriert leise Signale), „Attack“, „Release“ und „Beat-Boost“.
5. Die „Reaktions-Presets“ „Punchy“, „Smooth“, „Subtle“ und „Extrem“ setzen passende Werte auf einmal.
„Effekte speichern“ merkt sich die Effekte, „Effekte laden“ wendet sie auf den ausgewählten Text an. „Alle Effekte zurücksetzen“ schaltet alles ab.
Die Effekte sind nur sichtbar, während Audio läuft. Strobe löst erst oberhalb von 60 % Pegel aus.'''),
 ('Make text react to the music (audio reactive)',
  ['audio reactive','text reacts','music','bass','beat','pulsate','glow','shake','strobe','glitch','effects','preset','rhythm'],
  '''1. Select a text and open “Audio reactive (text)” in the player bar. Without a selected text you see the note “Please select a text first”.
2. “Audio Source”: “Bass (Kick/Drums)”, “Mid (Vocals/Melody)”, “Treble (Hi-Hats/Highs)”, “Volume (Overall)”, “Dynamic (Auto-Blend)” or an onset variant that responds to beats.
3. Under “Select Effects” switch on one or more effects: Color Rotation, Brightness, Pulsate, Glow, Shake, Bounce, Swing, Blink, Distortion, Strobe, RGB Glitch, 3D Perspective, Wave, Rotation, Elastic and Beat Pulse. Several effects can be combined.
4. Fine-tuning: “Smoothing” (low = fast reaction), plus under “Advanced Settings” “Threshold” (ignores quiet signals), “Attack”, “Release” and “Beat Boost”.
5. The “Reaction presets” “Punchy”, “Smooth”, “Subtle” and “Extreme” set suitable values at once.
“Save effects” remembers the effects, “Load effects” applies them to the selected text. “Reset all effects” switches everything off.
The effects are only visible while audio is playing. Strobe only triggers above 60 % level.'''),
 prov(Vi, f'{DE.split(":")[0]}:2057-2141', EN, 'src/components/text-manager/TextAudioReactivePanel.vue',
      'src/components/sticky-player-bar/TextAudioReactivePopover.vue', 'src/composables/audioReactive/useAudioReactiveTarget.ts'))

S += sec('visualizer', 'bedienung', 'text-standard', URL,
 ('Text-Einstellungen als Standard speichern',
  ['als standard speichern','standard','voreinstellung','vorlage','zurücksetzen','werkseinstellungen','gespeichert','merken','neue texte'],
  '''Damit neue Texte gleich im gewünschten Stil erscheinen:
1. Stellen Sie einen Text ein, entweder im Formular für einen neuen Text oder an einem ausgewählten Text.
2. Klicken Sie auf „Als Standard speichern“. Die Meldung „Einstellungen als Standard für neue Texte gespeichert“ bestätigt das.
Der Standard gilt für neue Texte aus dem Formular und für Texte, die Sie direkt auf dem Canvas tippen.
Zurück zu den Ausgangswerten: „Zurücksetzen“ im Formular oder „Standard zurücksetzen“ beim ausgewählten Text. Die Ausgangswerte sind Arial, Größe 48, Rot (#ff0000), zentriert, Deckkraft 100 %.
Gespeichert wird der Standard im Browser auf Ihrem Gerät, nicht auf dem Server. Er gilt daher nur in diesem Browser und geht verloren, wenn Sie die Websitedaten löschen oder ein privates Fenster nutzen. Bereits vorhandene Texte ändert der Standard nicht.'''),
 ('Save text settings as default',
  ['save as default','default','preset','template','reset','factory settings','saved','remember','new texts'],
  '''So that new texts appear in the style you want right away:
1. Set up a text, either in the form for a new text or on a selected text.
2. Click “Save as default”. The message “Settings saved as default for new texts” confirms it.
The default applies to new texts from the form and to texts you type directly on the canvas.
Back to the initial values: “Reset” in the form or “Reset default” on the selected text. The initial values are Arial, size 48, red (#ff0000), centered, opacity 100 %.
The default is stored in the browser on your device, not on the server. It therefore applies only in this browser and is lost if you clear the site data or use a private window. Existing texts are not changed by the default.'''),
 prov(Vi, DE, EN, 'src/lib/textDefaults.ts:170-225', 'src/components/text-manager/TextEditPanel.vue:14-50', f'{NEW}:20-100'))

S += sec('visualizer', 'faq', 'text-im-video', URL,
 ('Erscheinen Texte im Video, im Projekt und an Beat-Markern?',
  ['text im video','export','aufnahme','projekt speichern','projekt-datei','beat-marker','marker','zeitpunkt','liedtext','lyrics','untertitel','gespeichert'],
  '''- Im Video: Ja. Texte liegen auf dem Canvas und werden so aufgenommen, wie sie dort zu sehen sind, samt Animationen und Audio-Reaktiv-Effekten. Was während der Aufnahme ausgeblendet ist, fehlt auch im Video.
- Im Projekt: Ja. „Projekt-Datei speichern“ sichert Texte zusammen mit Bildern, Videos, Audio, Formen, Markern und allen Einstellungen in einer Datei. Mit „Projekt-Datei öffnen“ laden Sie alles wieder.
- An Beat-Markern: Einem Marker lässt sich im Beat-Marker-Fenster unter „Text“ ein Text zuweisen. Er erscheint dann zum Marker-Zeitpunkt auf dem Canvas. So lassen sich etwa Liedzeilen passend zur Musik einblenden. Auch Texte mit dem Kennzeichen „Nicht auf Canvas“ stehen dort zur Wahl.
- Zeitlich begrenzt: Schalten Sie in der Animation „Permanent anzeigen“ aus und stellen Sie die „Anzeigedauer“ ein (höchstens 2 Minuten).
Eine feste Höchstzahl an Texten gibt es nicht. Eine Funktion, die Liedtexte automatisch aus der Musik erkennt oder Untertitel-Dateien einliest, gibt es nicht.'''),
 ('Do texts appear in the video, in the project and at beat markers?',
  ['text in video','export','recording','save project','project file','beat marker','marker','timing','lyrics','subtitles','saved'],
  '''- In the video: yes. Texts are on the canvas and are recorded as they are shown there, including animations and audio reactive effects. Whatever is hidden during recording is also missing in the video.
- In the project: yes. “Save project file” stores texts together with images, videos, audio, shapes, markers and all settings in one file. With “Open project file” you load everything again.
- At beat markers: in the beat marker window you can assign a text to a marker under “Text”. It then appears on the canvas at the marker time. This way you can show lyric lines in time with the music. Texts with the badge “Not on canvas” are available there too.
- Time-limited: switch off “Display permanently” in the animation and set the “Display Duration” (2 minutes at most).
There is no fixed maximum number of texts. There is no function that detects lyrics from the music automatically or reads subtitle files.'''),
 prov(Vi, f'{DE.split(":")[0]}:1080-1083,1855-1856,2692-2697', EN, 'src/composables/textManager/useTextSequence.ts:39-45',
      'src/lib/displayDuration.ts'))

S += sec('visualizer', 'fehler', 'text-probleme', URL,
 ('Text-Manager: häufige Probleme und Lösungen',
  ['text verschwindet','verschwindet','sekunden','text weg','text nicht sichtbar','knopf grau','funktioniert nicht','auto-umbruch fehlt','text erscheint beim tippen','kein preset gespeichert','problem','fehler','hilfe'],
  '''- Der Knopf zum Hinzufügen reagiert nicht: Das Textfeld ist leer. Geben Sie zuerst Text ein.
- Der Text verschwindet nach kurzer Zeit: In der Animation ist „Permanent anzeigen“ ausgeschaltet. Schalten Sie es ein oder erhöhen Sie die „Anzeigedauer“.
- Der Text ist nicht mehr auf dem Canvas: Er steht noch im „Text-Verzeichnis“ mit „Nicht auf Canvas“. „Zurück auf den Canvas“ holt ihn zurück. Ein versehentliches Löschen nimmt auch Strg+Z zurück.
- Der Text ist nicht zu sehen: Prüfen Sie „Deckkraft“, die Textfarbe gegenüber dem Hintergrund und die Position. Die „Schnellauswahl“ „Zentrum“ setzt ihn in die Mitte. Läuft „Alle Texte nacheinander abspielen“, ist immer nur ein Text sichtbar; „Wiedergabe stoppen“ beendet das.
- Beim Tippen entsteht ungewollt ein Text: Ist nichts ausgewählt, legt ein getipptes Zeichen einen neuen Text an. Löschen Sie ihn mit Entf.
- „Auto-Umbruch“ fehlt: Der Knopf erscheint nur bei einzeiligem Text mit mehr als 60 Zeichen.
- Eingefügter Text steht in einer Zeile: Drücken Sie an den gewünschten Stellen Enter.
- „Bitte wählen Sie zuerst einen Text aus“: Für Audio-Reaktiv muss ein Text ausgewählt sein.
- „Kein Preset gespeichert“ bei „Effekte laden“: Speichern Sie zuerst mit „Effekte speichern“. „Keine Effekte zum Speichern“ heißt, dass am Text kein Effekt eingeschaltet ist.
- Der Text reagiert nicht auf die Musik: Die Effekte wirken nur, während Audio läuft. Senken Sie den „Schwellenwert“ oder wählen Sie eine andere „Audio-Quelle“.
- Der gespeicherte Standard ist weg: Er liegt im Browser und geht mit dem Löschen der Websitedaten verloren.'''),
 ('Text Manager: common problems and solutions',
  ['text disappears','disappears','seconds','text gone','text not visible','button greyed out','not working','auto-wrap missing','text appears when typing','no preset saved','problem','error','help'],
  '''- The add button does not respond: the text field is empty. Enter text first.
- The text disappears after a short time: “Display permanently” is switched off in the animation. Switch it on or increase the “Display Duration”.
- The text is no longer on the canvas: it is still in the “Text Directory” with “Not on canvas”. “Put back on canvas” brings it back. Ctrl+Z also undoes an accidental deletion.
- The text cannot be seen: check “Opacity”, the text color against the background and the position. The “Quick select” spot “Center” puts it in the middle. While “Play all texts in sequence” is running, only one text is visible at a time; “Stop playback” ends that.
- A text is created unintentionally while typing: if nothing is selected, a typed character creates a new text. Delete it with the Delete key.
- “Auto-wrap” is missing: the button only appears for single-line text with more than 60 characters.
- Pasted text is in one line: press Enter where you want the breaks.
- “Please select a text first”: a text must be selected for audio reactive.
- “No preset saved” on “Load effects”: save first with “Save effects”. “No effects to save” means no effect is switched on for the text.
- The text does not react to the music: the effects only work while audio is playing. Lower the “Threshold” or choose another “Audio Source”.
- The saved default is gone: it is stored in the browser and is lost when the site data is cleared.'''),
 prov(Vi, DE, EN, f'{FORM}:85-100', 'src/components/text-manager/text-animations/AnimationDisplayControls.vue',
      'src/lib/keyboard/shortcutRules.ts:78-94', 'src/lib/textDefaults.ts:170-225'))

write('visualizer', S, suffix='.extra')
