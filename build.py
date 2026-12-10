import json, os
# Source of truth: catalog.json (clips + sections) and youtube-ids.json (drive id -> youtube id).
# Run from the repo root: python3 build.py
here = os.path.dirname(os.path.abspath(__file__))
cat = json.load(open(os.path.join(here, 'catalog.json'), encoding='utf-8'))
yt = json.load(open(os.path.join(here, 'youtube-ids.json'), encoding='utf-8'))
# ids confirmed gone from the channel: fall back to the Drive stream instead of a dead embed
dead = set()
dead_p = os.path.join(here, 'dead-ids.json')
if os.path.exists(dead_p):
    dead = set(json.load(open(dead_p, encoding='utf-8')).get('ids', []))
for c in cat['clips']:
    y = yt.get(c['id']) or ''
    c['y'] = '' if y in dead else y
# playable work first inside every section; the rest stay in catalog order
cat['clips'].sort(key=lambda c: 0 if c['y'] else 1)
t = open(os.path.join(here, 'template.html'), encoding='utf-8').read()
assert '/*__DATA__*/' in t
open(os.path.join(here, 'index.html'), 'w', encoding='utf-8').write(t.replace('/*__DATA__*/', json.dumps(cat, ensure_ascii=False)))
print('clips:', len(cat['clips']), 'mapped:', sum(1 for c in cat['clips'] if c['y']))
