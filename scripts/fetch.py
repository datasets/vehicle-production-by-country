#!/usr/bin/env python3
"""Fetch OICA's per-year production and sales tables into archive/raw and list them in archive/sources.json.

OICA's site (WordPress + JetEngine) lists each year's files through its own AJAX endpoints, which is what the
page's year picker and "Download" buttons call. This script makes the same calls (the page's signatures are read
from the page HTML on every run), so it finds new years without a hard-coded file name. Files already archived
are kept; the files for the latest two years are fetched again, because OICA revises recent years.
Stdlib only. Every request sends the house User-Agent.
"""
import hashlib, json, os, re, sys, time, urllib.parse, urllib.request, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'archive', 'raw')
SRC = os.path.join(ROOT, 'archive', 'sources.json')
UA = 'datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)'
SITE = 'https://oica.net'
AJAX = SITE + '/wp-admin/admin-ajax.php'

# The list request each page's year picker sends (captured 2026-12-10, as ordered key/value pairs). The server
# checks the widget settings against signatures, so the settings are replayed unchanged; only the year and the
# signatures (read from the page on every run) are filled in.
TEMPLATES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'list_request_templates.json')))
KINDS = {
    'production': dict(page='/production-statistics/', provider='jet-engine/chart_all_production', element='chart_all_production',
                       first_year=1999, titles={'World Motor Vehicle': 'all_vehicles', 'Passenger Cars': 'cars', 'Commercial vehicles': 'light_commercial_vehicles'}),
    'sales': dict(page='/sales-statistics/', provider='jet-engine/chart_all_sales', element='chart_all_sales',
                  first_year=2005, titles={'World Motor Vehicle': 'all_vehicles', 'Passenger Cars': 'cars', 'Commercial': 'commercial_vehicles'}),
}


# 1999's posts link to by-economic-area tables, not by country; the by-country 1999 figures are in the 2000 files
SKIP_FILES = {'cl99type.pdf', 'vpwo-1.pdf', 'vulwo-1.pdf'}


def http(url, data=None, tries=3):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(list(data.items()) if isinstance(data, dict) else data).encode() if data else None, headers={'User-Agent': UA, 'Accept': '*/*'})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read()
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(5 * (i + 1))


def sig(html, key):
    m = re.search(r'"%s":"(v\d:[0-9a-f]+)"' % key, html)
    if not m: sys.exit('page changed: no %s on the page' % key)
    return m.group(1)


def list_posts(kind, cfg, html, year):
    qid = re.search(r'"query_id":(\d+)', html).group(1)
    m = re.search(r'"%s":\{"_jsf_query_signature":"(v\d:[0-9a-f]+)","_jsf_query_context":\{"rules":\{.*?\},"signature":"(v\d:[0-9a-f]+)"' % cfg['element'], html)
    if not m: sys.exit('page changed: no query context signature')
    qs, ctx, js = m.group(1), m.group(2), sig(html, 'jsf_signature')
    fill = {'query[_plain_query_statistic_chart_year]': str(year), 'defaults[_jsf_query_signature]': qs,
            'defaults[_jsf_query_context][signature]': ctx, 'query_context[signature]': ctx, 'settings[jsf_signature]': js}
    body = [(k, fill.get(k, v)) for k, v in TEMPLATES[kind]]
    out = json.loads(http(AJAX, body))
    if 'content' not in out: sys.exit('OICA list request refused: %r' % str(out)[:200])
    items = re.split(r'jet-listing-grid__item', out['content'])[1:]
    posts = []
    for it in items:
        pid = re.search(r'data-post-id="(\d+)"', it); t = re.search(r'<h2[^>]*>(.*?)</h2>', it)
        if pid and t: posts.append((pid.group(1), re.sub(r'&[a-z#0-9]+;', ' ', t.group(1)).strip()))
    return qid, posts


def popup_links(cfg, qid, post_id, year, popup):
    body = {'action': 'jet_popup_get_content', 'data[forceLoad]': 'true', 'data[popupId]': 'jet-popup-%s' % popup, 'data[loopDynamicPopup]': 'false',
            'data[isJetEngine]': 'true', 'data[listingSource]': 'query', 'data[listingId]': '5114', 'data[queryId]': qid, 'data[postId]': post_id,
            'data[filtered_query][_plain_query_statistic_chart_year]': str(year), 'data[popup_id]': popup, 'data[page_url]': SITE + cfg['page']}
    out = json.dumps(json.loads(http(AJAX, body)))
    return [l for l in re.findall(r'href=\\"([^\\]*)', out) if 'wp-content/uploads' in l and 'Commercial-Use' not in l]


def main():
    os.makedirs(RAW, exist_ok=True)
    old = {e['file']: e for e in json.load(open(SRC))} if os.path.exists(SRC) else {}
    this_year = datetime.date.today().year
    found = {}  # file -> entry
    for kind, cfg in KINDS.items():
        html = http(SITE + cfg['page']).decode('utf-8', 'replace')
        for year in range(this_year, cfg['first_year'] - 1, -1):
            qid, posts = list_posts(kind, cfg, html, year)
            for pid, title in posts:
                if re.search(r'\bQ\d\b', title): continue  # year-to-date quarter tables: only full years are kept
                typ = next((v for k, v in cfg['titles'].items() if title.startswith(k)), None)
                if typ is None: continue
                links = popup_links(cfg, qid, pid, year, '7733') or ([] if kind == 'sales' else popup_links(cfg, qid, pid, year, '7534'))
                for url in links[:1]:
                    f = url.split('/')[-1]
                    if f in found or f in SKIP_FILES: continue
                    found[f] = dict(kind=kind, type=typ, label=title, url=url, file=f, year=year)
            time.sleep(1)
    if not any(e['kind'] == 'production' and e['year'] >= this_year - 2 for e in found.values()):
        sys.exit('no recent production files found; OICA page changed?')
    latest = {k: max(e['year'] for e in found.values() if e['kind'] == k) for k in KINDS}
    manifest = []
    for f, e in sorted(found.items()):
        path = os.path.join(RAW, f)
        recent = e['year'] >= latest[e['kind']] - 1
        if recent or not os.path.exists(path):
            data = http(e['url'])
            if len(data) < 4000 or data[:5] in (b'<!DOC', b'<html'): sys.exit('bad download for %s (%d bytes)' % (e['url'], len(data)))
            if not os.path.exists(path) or open(path, 'rb').read() != data:
                open(path, 'wb').write(data)
                print('updated', f)
            time.sleep(1)
        prev = old.get(f, {})
        sha = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        manifest.append(dict(kind=e['kind'], type=e['type'], label=e['label'], url=e['url'], file=f, sha256=sha,
                             retrieved=prev.get('retrieved') if prev.get('sha256') == sha else datetime.date.today().isoformat()))
    # keep archived entries OICA no longer lists (older vintages are still the source of their years)
    listed = {m['file'] for m in manifest}
    manifest += [e for f, e in old.items() if f not in listed]
    json.dump(manifest, open(SRC, 'w'), indent=1)
    print('files', len(manifest))


if __name__ == '__main__':
    main()
