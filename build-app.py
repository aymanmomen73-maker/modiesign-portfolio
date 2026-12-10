import json, os
# Builds the mobile-app preview (app/index.html) from the same sources as the site:
# catalog.json (clips + sections) and youtube-ids.json (drive id -> youtube id).
# The live desktop site (index.html) is NOT touched by this script.
# Run from the repo root: python3 build-app.py
here = os.path.dirname(os.path.abspath(__file__))
cat = json.load(open(os.path.join(here, 'catalog.json'), encoding='utf-8'))
yt = json.load(open(os.path.join(here, 'youtube-ids.json'), encoding='utf-8'))

groups = []
for part in cat.get('sections', []):
    for item in part.get('items', []):
        subs = item.get('subs') or []
        if subs:
            for s in subs:
                groups.append({'key': s['key'], 'title': item['title'] + ' · ' + s['title'], 'part': part['part']})
        else:
            groups.append({'key': item['key'], 'title': item['title'], 'part': part['part']})

dead = set()
dead_p = os.path.join(here, 'dead-ids.json')
if os.path.exists(dead_p):
    dead = set(json.load(open(dead_p, encoding='utf-8')).get('ids', []))

clips = []
for c in cat['clips']:
    y = yt.get(c['id']) or ''
    if not y:
        continue
    if y in dead:
        y = ''  # removed from YouTube: play the Drive original inline instead
    r = c.get('r') or 0
    clips.append({'id': c['id'], 'g': c['g'], 'n': c['n'], 'y': y, 't': c.get('t') or '', 'ar': r})

counts = {}
for c in clips:
    counts[c['g']] = counts.get(c['g'], 0) + 1
for g in groups:
    g['count'] = counts.get(g['key'], 0)
# any group in the clips but missing from sections still gets a row
known = {g['key'] for g in groups}
for k in counts:
    if k not in known:
        groups.append({'key': k, 'title': k, 'part': 'أعمال', 'count': counts[k]})

order = []
order_p = os.path.join(here, 'app-order.json')
if os.path.exists(order_p):
    order = json.load(open(order_p, encoding='utf-8')).get('order', [])
rank = {k: i for i, k in enumerate(order)}
clips.sort(key=lambda c: (rank.get(c['id'], len(order)),))

data = {
    'clips': clips,
    'groups': groups,
    'parts': [{'part': p['part'], 'partNote': p.get('partNote', '')} for p in cat.get('sections', [])],
    'mapped': len(clips),
}

tpl_path = os.path.join(here, 'app', 'app-template.html')
t = open(tpl_path, encoding='utf-8').read()
assert '/*__DATA__*/' in t
out = t.replace('/*__DATA__*/', json.dumps(data, ensure_ascii=False))
open(os.path.join(here, 'app', 'index.html'), 'w', encoding='utf-8').write(out)
print('app clips:', len(clips), 'groups:', len(groups))
