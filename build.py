import json, re, html

src = open('/downloads/modi-fix/src/data.ts', encoding='utf-8').read()
m = re.search(r'export const clips: Clip\[\] = (\[.*?\])\.map', src, re.S)
arr = json.loads(m.group(1))
import os
ytmap = {}
if os.path.exists('/downloads/modi-site/youtube-ids.json'):
    ytmap = json.load(open('/downloads/modi-site/youtube-ids.json', encoding='utf-8'))
clips = [{'g': c['g'], 'id': c['id'], 'n': c['n'], 't': c.get('_t'), 'r': c.get('r') or 0, 'y': ytmap.get(c['id']) or ''} for c in arr]

sections = [
  {'part': 'الذكاء الاصطناعي AI', 'partNote': 'أعمال بالذكاء الاصطناعي', 'items': [
    {'key': 'ai_islamic', 'title': 'الاسلاميات', 'subs': [{'key': 'ai_islamic_anim', 'title': 'الانيميشن'}, {'key': 'ai_islamic_real', 'title': 'الحقيقي'}]},
    {'key': 'ai_ads', 'title': 'الاعلانات'},
    {'key': 'ai_songs', 'title': 'الاغاني'},
    {'key': 'ai_anim', 'title': 'الانيميشن'},
    {'key': 'ai_companies', 'title': 'الشركات'},
  ]},
  {'part': 'المونتاج الاحترافي', 'partNote': 'مونتاج لشركات وعلامات تجارية', 'items': [
    {'key': 'pro_machines', 'title': 'ماكينات toplaser'},
    {'key': 'pro_LONG', 'title': 'LONG'},
    {'key': 'pro_Montag', 'title': 'Montag + AI'},
    {'key': 'pro_Short', 'title': 'Short'},
  ]},
]

data = {'clips': clips, 'sections': sections}
html_doc = open('/downloads/modi-site/template.html', encoding='utf-8').read()
html_doc = html_doc.replace('/*__DATA__*/', json.dumps(data, ensure_ascii=False))
open('/downloads/modi-site/index.html', 'w', encoding='utf-8').write(html_doc)
print('clips:', len(clips))
