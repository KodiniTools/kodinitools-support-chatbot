"""Hilfsfunktionen für die Erstfassung der Abschnitte (Entwürfe). Danach werden die JSON-Dateien direkt gepflegt."""
import json, os
K = 'https://kodinitools.com'
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'kb', 'sections')

COMMITS = {
 'Kodinitools-Home':'252ea346bf','Audiokonverter':'c8c8a868b9','MP3-Konverter':'0795dae592','Audio-Cutter':'bed9af2e28',
 'Audio-Normalizer':'9c3a8c07f9','Equalizer-19':'3b0da9904e','Interaktiver-Audioequalizer':'51b33f1096','Playlist-Generator':'ef596cb7d2',
 'Playliste-Konverter':'eb9faed07c','Videokonverter':'ce1f3bf871','Visualizer':'3b48bf1da9','Bildkonverter':'4b55cf25ec',
 'Bilder-Batchbearbeitung':'2639559528','Collage-Maker':'96c297b33a','Kodini-Color-Extractor':'5a900644f8','Favicon-Tool':'f33378e28e',
 'Kodini-Bildergalerie':'cb1fd70003','Text-Editor':'929eeea43c','PDF-EDITOR':'2c6d4a9144','Ultimativer-Musikplayer':'a395d07b33',
 'Moderner-Musikplayer':'f5628622d3','Alarmtool':'8fd921d99f',
}

def prov(repo, *paths):
    out = []
    for p in paths:
        path, _, lines = p.partition(':')
        e = {'repo': repo, 'commit': COMMITS[repo], 'path': path}
        if lines: e['lines'] = lines
        out.append(e)
    return out

def sec(tool, topic, slug, url_path, de, en, provenance, facts=(), note=None):
    """de/en = (title, [keywords], content). url_path relativ zu kodinitools.com."""
    res = []
    for lang, (title, kw, content) in (('de', de), ('en', en)):
        topic_id = topic
        url = f'{K}{url_path}' + ('' if lang == 'de' else ('&' if '?' in url_path else '?') + 'lang=en')
        s = {'id': f'{tool}.{topic_id}.{slug}.{lang}', 'tool_id': tool, 'lang': lang, 'topic': topic_id,
             'status': 'entwurf', 'title': title, 'keywords': kw, 'public_url': url, 'content': content.strip(),
             'facts': list(facts), 'provenance': provenance}
        if note: s['review_note'] = note
        res.append(s)
    return res

def write(tool, sections, suffix=''):
    """suffix='.extra' schreibt <tool>.extra.json (Ergänzungen neben der Erstfassung)."""
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f'{tool}{suffix}.json'), 'w', encoding='utf8') as f:
        json.dump({'tool_id': tool, 'sections': sections}, f, ensure_ascii=False, indent=2)
        f.write('\n')
