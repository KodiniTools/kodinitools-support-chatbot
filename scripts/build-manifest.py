# Einmaliges Hilfsskript: erzeugt kb/sources.json (danach wird die Datei direkt gepflegt).
import json
K='https://kodinitools.com'
def u(p, app=None):
    d={'public_url':{'de':f'{K}{p}','en':f'{K}{p}?lang=en'}}
    if app: d['app_url']={'de':f'{K}{app}','en':f'{K}{app}?lang=en'}
    return d
def rc(repo,path,pattern): return {'repo':repo,'path':path,'pattern':pattern}
def fact(i,desc,exp,repo=None,live=None):
    f={'id':i,'description':desc,'expected':exp}
    if repo: f['repo_check']=repo
    if live: f['live_check']=live
    return f
repos=[('Alarmtool','alarmtool'),('Audio-Cutter','audio-cutter'),('Audio-Normalizer','audio-normalizer'),('Audiokonverter','audiokonverter'),('Bilder-Batchbearbeitung','bilder-batchbearbeitung'),('Bildkonverter','bildkonverter'),('Collage-Maker','collage-maker'),('Equalizer-19','equalizer-19'),('Favicon-Tool','favicon-tool'),('Interaktiver-Audioequalizer','interaktiver-audioequalizer'),('Kodini-Bildergalerie','kodini-bildergalerie'),('Kodini-Color-Extractor','kodini-color-extractor'),('Kodinitools-Home','kodinitools-home'),('MP3-Konverter','mp3-konverter'),('Moderner-Musikplayer','moderner-musikplayer'),('PDF-EDITOR','pdf-editor'),('Playlist-Generator','playlist-generator'),('Playliste-Konverter','playliste-konverter'),('Text-Editor','text-editor'),('Ultimativer-Musikplayer','ultimativer-musikplayer'),('Videokonverter','videokonverter'),('Visualizer','visualizer')]
T=[]
def tool(tid,de,en,repo,proc,urls,aliases,files,facts=()):
    T.append({'tool_id':tid,'published':True,'name':{'de':de,'en':en},'repo':repo,'processing':proc,**urls,'aliases':aliases,'allowed_files':files,'facts':list(facts)})

tool('startseite','KodiniTools Startseite','KodiniTools home page','Kodinitools-Home',None,u('/'),
 ['startseite','kodinitools','homepage','home page','übersicht','alle tools','all tools','tools','ihre tools','your tools'],
 ['src/locales/de.json','src/locales/en.json','src/content/toolCatalog.ts'])
A='Audiokonverter'
tool('audiokonverter','Audio-Konverter','Audio Converter',A,'hybrid',u('/audiokonverter/','/audiokonverter/app'),
 ['audiokonverter','audio konverter','audio-konverter','audio converter','audio umwandeln','musik umwandeln','wav in mp3','flac in mp3','convert audio'],
 ['src/locales/de.ts','src/locales/en.ts','src/components/ConversionSettings.vue','src/components/FileUpload.vue','src/utils/audioFiles.ts','src/utils/unzipAudio.ts','src/services/WasmAudioService.ts','backend/server.js'],
 [fact('audiokonverter.max_file_mb','Höchstgröße pro Datei in MB','300',rc(A,'src/utils/audioFiles.ts',r'MAX_FILE_SIZE = (\d+) \* 1024')),
  fact('audiokonverter.local_threshold_mb','Bis zu dieser Größe (MB) wird im Browser umgewandelt','20',rc(A,'src/services/WasmAudioService.ts',r'WASM_THRESHOLD = (\d+) \*')),
  fact('audiokonverter.result_ttl_h','Ergebnisse werden nach so vielen Stunden entfernt (Code-Standard)','6',rc(A,'backend/server.js',r': (\d+) \* 60 \* 60 \* 1000'))])
M='MP3-Konverter'
tool('mp3-konverter','MP3-Konverter','MP3 Converter',M,'server',u('/mp3konverter/','/mp3konverter/app/'),
 ['mp3 konverter','mp3-konverter','mp3konverter','mp3 converter','in mp3 umwandeln','convert to mp3'],
 ['src/locales/de.json','src/locales/en.json','src/stores/converter.js','backend/server.js'],
 [fact('mp3-konverter.ui_limit','In der Oberfläche genannte Höchstgröße (Kodini: 100 MB nennen)','100 MB',rc(M,'src/locales/de.json',r'bis (\d+ MB)')),
  fact('mp3-konverter.result_ttl_min','Nicht gespeicherte Ergebnisse werden nach so vielen Minuten entfernt (Code-Standard)','60',rc(M,'backend/server.js',r'undefined \? (\d+) \* 60 \* 1000'))])
C='Audio-Cutter'
tool('audio-cutter','Audio-Schneider','Audio Cutter',C,'hybrid',u('/audio-cutter/','/audio-cutter/app'),
 ['audio schneider','audio-schneider','audio cutter','audio-cutter','audio schneiden','mp3 schneiden','cut audio','trim audio'],
 ['src/i18n/locales/de.ts','src/i18n/locales/en.ts','src/stores/audioCutter.ts','server/index.js'],
 [fact('audio-cutter.server_max_mb','Höchstgröße im Server-Modus in MB','300',rc(C,'server/index.js',r'MAX_FILE_MB\) \|\| (\d+)'))])
tool('audio-normalizer','Audio-Normalizer','Audio Normalizer','Audio-Normalizer','browser',u('/audionormalisierer/','/audionormalisierer/app'),
 ['audio normalizer','audio-normalizer','audionormalisierer','normalisierer','lautstärke angleichen','normalize audio','lufs'],
 ['src/locales/de.json','src/locales/en.json','src/data/presets.ts','src/utils/audioUtils.ts'])
E='Equalizer-19'
tool('equalizer-19','19-Band EQ Pro','19-Band EQ Pro',E,'browser',u('/equaliser19/','/equaliser19/app'),
 ['equalizer 19','equaliser19','19 band','19-band eq','eq pro','equalizer mit aufnahme','19-band equalizer'],
 ['src/i18n/de.ts','src/i18n/en.ts','src/utils/offlineRender.ts'],
 [fact('equalizer-19.offline_max_min','Offline-Export höchstens so viele Minuten','20',rc(E,'src/utils/offlineRender.ts',r'MAX_EXPORT_SECONDS = (\d+) \* 60'))])
tool('interaktiver-audioequalizer','Interaktiver Audio-Equalizer','Interactive Audio Equalizer','Interaktiver-Audioequalizer','browser',u('/audioequalizer/','/audioequalizer/app'),
 ['interaktiver equalizer','interaktiver audio-equalizer','audioequalizer','15-band equalizer','15 band','interactive equalizer'],
 ['src/stores/i18n.js','src/composables/useAudioEqualizer.js','src/stores/presets.js'])
tool('playlist-generator','Wiedergabelisten-Generator','Audio Playlist Generator','Playlist-Generator','browser',u('/playlist_generator/','/playlist_generator/app'),
 ['playlist generator','playlist-generator','wiedergabelisten-generator','wiedergabeliste erstellen','m3u erstellen','create playlist','m3u'],
 ['src/i18n/de.ts','src/i18n/en.ts','src/stores/playlist.ts','src/components/PlaylistConfig.vue','src/utils/zipArchive.ts'])
P='Playliste-Konverter'
tool('playliste-konverter','Wiedergabelisten-Konverter','Playlist to WebM Converter',P,'server',u('/playlistkonverter/','/playlistkonverter/app.html'),
 ['wiedergabelisten-konverter','playlist konverter','playlistkonverter','playliste konverter','tracks zusammenfügen','audio zusammenfügen','merge audio','playlist to webm','playlist converter'],
 ['src/i18n/locales/de.json','src/i18n/locales/en.json','src/stores/converter.ts','server/config.js','index.html'],
 [fact('playliste-konverter.max_file_mb','Höchstgröße pro Datei in MB','500',rc(P,'server/config.js',r'MAX_FILE_SIZE, (\d+) \* 1024 \*\* 2')),
  fact('playliste-konverter.max_total_gb','Höchstgröße pro Sitzung in GB','5',rc(P,'server/config.js',r'MAX_PLAYLIST_SIZE, (\d+) \* 1024 \*\* 3')),
  fact('playliste-konverter.max_files','Höchstzahl Dateien pro Upload','200',rc(P,'server/config.js',r'MAX_FILES = (\d+)')),
  fact('playliste-konverter.session_ttl_min','Sitzung wird nach so vielen Minuten Inaktivität entfernt (Code-Standard)','60',rc(P,'server/config.js',r'SESSION_MAX_AGE = (\d+) \* 60 \* 1000'))])
V='Videokonverter'
tool('videokonverter','Videokonverter','Video Converter',V,'server',u('/videokonverter/','/videokonverter/app/'),
 ['videokonverter','video konverter','video converter','video umwandeln','mp4 umwandeln','convert video'],
 ['frontend/js/i18n.js','frontend/js/converter.js','frontend/index.html','backend/src/config.ts','backend/src/routes/convert.ts'],
 [fact('videokonverter.max_gb','Höchstgröße pro Datei in GB','5',rc(V,'backend/src/config.ts',r'maxFileSizeGB: (\d+)'),{'url':f'{K}/videokonverter/','pattern':r'bis (\d+) GB'}),
  fact('videokonverter.cleanup_min','Nicht heruntergeladene Dateien werden nach so vielen Minuten gelöscht (Code-Standard)','15',rc(V,'backend/src/config.ts',r'maxAgeMs: (\d+) \* 60 \* 1000'))])
Vi='Visualizer'
tool('visualizer','Audio-Visualizer','Audio Visualizer',Vi,'hybrid',u('/visualizer/','/visualizer/app'),
 ['visualizer','audio visualizer','audio-visualizer','musikvideo erstellen','audio video','music video'],
 ['src/lib/i18n/de.ts','src/lib/i18n/en.ts','server/routes/api.js'],
 [fact('visualizer.upload_max_gb','Höchstgröße für Server-Umwandlung in GB','5',rc(Vi,'server/routes/api.js',r'fileSize: (\d+) \* 1024 \* 1024 \* 1024')),
  fact('visualizer.cleanup_min','Server-Dateien werden nach so vielen Minuten entfernt (Code-Standard)','60',rc(Vi,'server/routes/api.js',r'const maxAge = (\d+) \* 60 \* 1000'))])
B='Bildkonverter'
tool('bildkonverter','Bildkonverter','Image Converter',B,'hybrid',u('/bildkonverter/'),
 ['bildkonverter','bild konverter','image converter','bild umwandeln','jpg in png','heic in jpg','webp umwandeln','convert image'],
 ['src/i18n/de.ts','src/i18n/en.ts','backend-deploy/routes/convert.js','src/utils/fileUtils.ts','src/utils/formatInfo.ts','src/utils/exportUtils.ts'],
 [fact('bildkonverter.server_max_mb','Höchstgröße für Server-Formate in MB','300',rc(B,'backend-deploy/routes/convert.js',r'fileSize: (\d+) \* 1024 \* 1024'))])
Ba='Bilder-Batchbearbeitung'
tool('bilder-batchbearbeitung','Batch Bildbearbeitung','Batch Image Editor',Ba,'hybrid',u('/bilderseriebearbeiten/','/bilderseriebearbeiten/app'),
 ['batch bildbearbeitung','bilder batchbearbeitung','bilderserie','bilderseriebearbeiten','viele bilder bearbeiten','batch image editor','bulk image editor'],
 ['src/locales/de.json','src/locales/en.json','src/lib/features/import-zip.ts','src/lib/features/export-svg.ts','backend/main.py'],
 [fact('bilder-batchbearbeitung.zip_max_images','Höchstzahl Bilder beim ZIP-Import','2000',rc(Ba,'src/lib/features/import-zip.ts',r'ZIP_MAX_IMAGES = (\d+)')),
  fact('bilder-batchbearbeitung.svg_max_mb','Höchstgröße pro Bild für SVG-Export in MB','20',rc(Ba,'backend/main.py',r'MAX_FILE_SIZE = (\d+) \* 1024'))])
Co='Collage-Maker'
tool('collage-maker','Fotocollage','Photo Collage',Co,'browser',u('/collagemaker/','/collagemaker/editor'),
 ['fotocollage','collage','collage maker','collagemaker','photo collage','collage erstellen','collage-maker'],
 ['src/i18n/de.ts','src/i18n/en.ts','src/components/ImageUploader.vue','src/components/ExportControls.vue'],
 [fact('collage-maker.max_image_mb','Höchstgröße pro Bild in MB','50',rc(Co,'src/components/ImageUploader.vue',r'file\.size <= (\d+) \* 1024 \* 1024'))])
tool('color-extractor','Kodini Farbextraktor','Kodini Color Extractor','Kodini-Color-Extractor','browser',u('/kodini-color-extractor/','/kodini-color-extractor/app'),
 ['farbextraktor','color extractor','colour extractor','farbpalette','farben aus bild','farbgenerator','color palette'],
 ['src/i18n/translations.ts','src/lib/core/paletteExport.ts'])
F='Favicon-Tool'
tool('favicon-tool','Favicon-Generator','Favicon Generator',F,'server',u('/favicon-tool/','/favicon-tool/app'),
 ['favicon','favicon generator','favicon-generator','favicon tool','favicon konverter','ico erstellen','website icon'],
 ['src/locales/de.ts','src/locales/en.ts','src/lib/constants.ts'],
 [fact('favicon-tool.max_mb','Höchstgröße des Bildes in MB','10',rc(F,'src/lib/constants.ts',r'MAX_BYTES = (\d+) \* 1024'))])
tool('bildergalerie','Bildergalerie','Discover the world in pictures','Kodini-Bildergalerie','server',u('/bildergalerie/'),
 ['bildergalerie','galerie','gallery','image gallery','discover the world in pictures','entdecke die welt in bildern','bilder kaufen','buy images'],
 ['src/i18n/locales/de.ts','src/i18n/locales/en.ts','backend/api/orders.php'],
 [fact('bildergalerie.download_days','Gekaufte Bilder: Download-Zeitraum in Tagen','30',rc('Kodini-Bildergalerie','backend/api/orders.php',r"ORDER_DOWNLOAD_DAYS', (\d+)")),
  fact('bildergalerie.max_downloads','Gekaufte Bilder: höchstens so viele Downloads','20',rc('Kodini-Bildergalerie','backend/api/orders.php',r"ORDER_MAX_DOWNLOADS', (\d+)"))])
tool('text-editor','Texteditor','Text Editor','Text-Editor','browser',u('/texteditor/','/texteditor/app'),
 ['texteditor','text editor','text-editor','markdown editor','notizen','txt bearbeiten'],
 ['src/i18n/messages.ts','src/components/EditorToolbar.vue'])
Pd='PDF-EDITOR'
tool('pdf-editor','PDF-Editor','PDF Editor',Pd,'browser',u('/pdf-editor/','/pdf-editor/app'),
 ['pdf editor','pdf-editor','pdf bearbeiten','pdf zusammenfügen','pdf schwärzen','pdf unterschreiben','edit pdf','merge pdf','sign pdf'],
 ['src/i18n/locales/de.ts','src/i18n/locales/en.ts','src/stores/document.ts','src/lib/image.ts','src/components/SignatureDialog.vue','README.md'],
 [fact('pdf-editor.max_pdf_mb','Höchstgröße PDF in MB','100',rc(Pd,'src/stores/document.ts',r'MAX_FILE_BYTES = (\d+) \* 1024')),
  fact('pdf-editor.max_image_mb','Höchstgröße Bild in MB','20',rc(Pd,'src/lib/image.ts',r'MAX_IMAGE_BYTES = (\d+) \* 1024')),
  fact('pdf-editor.max_signature_mb','Höchstgröße Signaturbild in MB','5',rc(Pd,'src/components/SignatureDialog.vue',r'MAX_UPLOAD_BYTES = (\d+) \* 1024'))])
tool('ultimativer-musikplayer','Musikplayer','Music Player','Ultimativer-Musikplayer','browser',u('/ultimativer-musikplayer/','/ultimativer-musikplayer/app/'),
 ['musikplayer','ultimativer musikplayer','music player','audio player','mp3 abspielen','play music'],
 ['src/components/vue/ultimativer-musikplayer/i18n/locales/de.js','src/components/vue/ultimativer-musikplayer/i18n/locales/en.js'])
tool('moderner-musikplayer','Moderner Musikplayer','Modern Music Player','Moderner-Musikplayer','server',u('/modernermusikplayer/'),
 ['moderner musikplayer','modernermusikplayer','radio','kodinitools radio','radio player','modern music player','webradio'],
 ['src/locales/de.json','src/locales/en.json'])
tool('alarmtool','Alarmtool','Alarm Tool','Alarmtool','browser',u('/alarmtool/','/alarmtool/app/'),
 ['alarmtool','alarm tool','alarmton','alarm sound','sirene','weckton','alarm erstellen'],
 ['src/i18n/de.ts','src/i18n/en.ts'])

m={'schema_version':1,
 'site':{'overview_url':{'de':f'{K}/','en':f'{K}/?lang=en'},'contact_url':{'de':f'{K}/kontaktformular/','en':f'{K}/kontaktformular/?lang=en'}},
 'excluded_tools':['video-cutter'],
 'forbidden_terms':['pdf-editor-privat','Video-Cutter','Video schneiden','Basic Auth','Gemini','Lyria','dcraw','vtracer','FastAPI','Express','Administrator','administrator','Ramic'],
 'repos':[{'name':n,'github':f'kodinitools/{g}','branch':'main'} for n,g in repos],
 'tools':T}
json.dump(m,open('kb/sources.json','w'),ensure_ascii=False,indent=2); open('kb/sources.json','a').write('\n')
print(len(T))
