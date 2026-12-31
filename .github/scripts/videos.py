"""Houdt de video's van het YouTube-kanaal bij.

data/youtube.js : v = nieuwste video's [id, titel, datum, short, begintijd van een geplande premiere], p = datum van de nieuwste video per afspeellijst
data/ytinfo.js  : de beschrijving bij elke video (samenvatting en hoofdstukken)
"""
import datetime, json, re, sys, time, urllib.error, urllib.request
import xml.etree.ElementTree as ET

FEED = 'https://www.youtube.com/feeds/videos.xml?'
KANAAL = 'channel_id=UCv5SQgBP1dG6CrbbOaWBuUA'
N = {'a': 'http://www.w3.org/2005/Atom', 'y': 'http://www.youtube.com/xml/schemas/2015', 'm': 'http://search.yahoo.com/mrss/'}


def haal(vraag, pogingen=4):
    for i in range(pogingen):
        try:
            return urllib.request.urlopen(urllib.request.Request(FEED + vraag, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()
        except Exception as fout:
            print('poging', i + 1, vraag, fout)
            if i + 1 < pogingen:
                time.sleep(8 * (i + 1))
    return None


def lees(xml):
    uit = []
    for e in ET.fromstring(xml).findall('a:entry', N):
        link = e.find('a:link', N)
        v = [e.findtext('y:videoId', '', N), e.findtext('a:title', '', N).strip(), e.findtext('a:published', '', N)[:19] + 'Z',
             1 if link is not None and '/shorts/' in link.get('href', '') else 0]
        if v[0] and v[1]:
            uit.append((v, uitleg(e.findtext('m:group/m:description', '', N) or '')))
    return uit


def gepland(vid):
    """Begintijd als de video nog in premiere moet gaan, anders None. Lukt het niet, dan ook None."""
    try:
        q = urllib.request.Request('https://www.youtube.com/watch?v=' + vid, headers={'User-Agent': 'Mozilla/5.0', 'Accept-Language': 'nl'})
        h = urllib.request.urlopen(q, timeout=30).read().decode('utf-8', 'ignore')
    except Exception as fout:
        print('premiere', vid, fout)
        return None
    m = re.search(r'"startTimestamp":"([^"]+)"', h)
    if not m or '"isUpcoming":true' not in h:
        return None
    t = datetime.datetime.fromisoformat(m.group(1).replace('Z', '+00:00')).astimezone(datetime.timezone.utc)
    return t.strftime('%Y-%m-%dT%H:%M:%SZ')


def weg(vid):
    """Waar als YouTube zegt dat de video niet meer bestaat of prive is. Bij twijfel: niet weg."""
    try:
        urllib.request.urlopen(urllib.request.Request('https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v=' + vid, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()
    except urllib.error.HTTPError as fout:
        return fout.code in (403, 404)
    except Exception as fout:
        print('controle', vid, fout)
    return False


def uitleg(t):
    """Regels met alleen hashtags weg, dubbele witregels weg."""
    r = [x.rstrip() for x in t.splitlines() if not re.fullmatch(r'\s*(#\S+\s*)+', x)]
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(r)).strip()


def open_js(naam, leeg):
    try:
        return json.loads(open(f'data/{naam}.js', encoding='utf-8').read().split(']=', 1)[1].strip().rstrip(';'))
    except Exception as fout:
        print(naam, fout)
        return leeg


def schrijf(naam, d):
    with open(f'data/{naam}.js', 'w', encoding='utf-8') as f:
        f.write(f'(window.GD=window.GD||{{}})["{naam}"]=' + json.dumps(d, ensure_ascii=False, indent=0) + ';\n')


def main():
    xml = haal(KANAAL)
    nieuw = lees(xml) if xml else []
    if not nieuw:
        sys.exit('YouTube gaf geen lijst; er is niets veranderd.')
    yt, info = open_js('youtube', {'v': [], 'p': {}}), open_js('ytinfo', {})
    info.update({v[0]: d for v, d in nieuw if d})
    # De lijst van YouTube heeft de nieuwste video's. Staat een video uit diezelfde tijd er niet in, dan is hij verwijderd.
    lijst, oudste = {v[0] for v, _ in nieuw}, min(v[2] for v, _ in nieuw)
    dagelijks = datetime.datetime.now(datetime.timezone.utc).hour < 3
    for v in list(yt['v']):
        if v[0] not in lijst and (v[2] > oudste or dagelijks and weg(v[0])):
            print('verwijderd', v[0], v[1])
            yt['v'].remove(v)
            info.pop(v[0], None)
    alles = {v[0]: v for v in yt['v']}
    alles.update({v[0]: v for v, _ in nieuw})
    yt['v'] = sorted(alles.values(), key=lambda v: v[2], reverse=True)[:40]
    for v in yt['v'][:12]:
        begin = gepland(v[0])
        del v[4:]
        if begin:
            v.append(begin)
    # Alle afspeellijsten: de eerste keer en daarna een keer per dag.
    if len(info) < 100 or dagelijks:
        for _, lijsten in open_js('kanaal', []):
            for p in lijsten:
                xml = haal('playlist_id=' + p[0], 2)
                rij = lees(xml) if xml else []
                if rij:
                    yt['p'][p[0]] = max(v[2] for v, _ in rij)[:10]
                    info.update({v[0]: d for v, d in rij if d})
                time.sleep(.4)
    schrijf('youtube', yt)
    schrijf('ytinfo', info)
    print(len(yt['v']), 'video\'s,', len(info), 'beschrijvingen')


if __name__ == '__main__':
    main()
