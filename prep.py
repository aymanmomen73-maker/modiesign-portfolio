import json, os, subprocess, sys

SITE = '/downloads/modi-site'
BATCH = '/downloads/batch'
CHUNK = 22 * 1024 * 1024

state = json.load(open(f'{SITE}/batch-state.json', encoding='utf-8'))
sizes = {k: v.get('bytes') for k, v in state.items() if v.get('bytes')}

def prep(did):
    """Download + chunk + generate JS for one clip. Returns meta dict."""
    d = f'{BATCH}/{did}'
    os.makedirs(d, exist_ok=True)
    meta_p = f'{d}/meta.json'
    if os.path.exists(meta_p):
        return json.load(open(meta_p, encoding='utf-8'))
    name = state[did]['n']
    src = f'{d}/src.mp4'
    if not os.path.exists(src):
        subprocess.run(['curl', '-sL', '-o', src,
            f'https://drive.usercontent.google.com/download?id={did}&export=download&confirm=t'], check=True)
    size = os.path.getsize(src)
    exp = sizes.get(did)
    if exp and size != exp:
        raise SystemExit(f'SIZE MISMATCH {did}: got {size} expected {exp}')
    nchunks = max(1, (size + CHUNK - 1) // CHUNK)
    chunks = []
    if nchunks == 1:
        chunks = ['src.mp4']
    else:
        with open(src, 'rb') as f:
            for i in range(nchunks):
                cp = f'{d}/chunk{i:03d}'
                with open(cp, 'wb') as o:
                    o.write(f.read(CHUNK))
                chunks.append(f'chunk{i:03d}')
        os.remove(src)
    fn = name.replace('/', '-') + '.mp4'
    # transfer.js: move staged chunks to YouTube real input
    tr = f'''{{
  const stage = document.getElementById('tmpStage');
  if (!window._chunks) {{ window._chunks = []; }}
  const cur = stage.files[0];
  if (cur) {{ window._chunks.push(cur); }}
  if (window._chunks.length < {nchunks}) {{ return 'staged ' + window._chunks.length + '/{nchunks}'; }}
  const real = document.querySelector('ytcp-uploads-dialog input[type=file]');
  const dt = new DataTransfer();
  const total = window._chunks.reduce((n, f) => n + f.size, 0);
  dt.items.add(new File(window._chunks, {json.dumps(fn, ensure_ascii=False)}, {{type: 'video/mp4'}}));
  real.files = dt.files;
  real.dispatchEvent(new Event('change', {{bubbles: true}}));
  const dlg = document.querySelector('ytcp-uploads-dialog');
  window._chunks = [];
  stage.value = '';
  return JSON.stringify({{moved: total, videoId: dlg ? dlg.videoId : null}});
}}'''
    open(f'{d}/transfer.js', 'w', encoding='utf-8').write(tr)
    # details.js: title, audience, 3x next, unlisted, save. Awaits between steps.
    det = f'''{{
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const dlg = document.querySelector('ytcp-uploads-dialog');
  await sleep(2500);
  const tb = document.querySelector('#title-textarea #textbox');
  if (tb) {{
    tb.textContent = {json.dumps(name, ensure_ascii=False)};
    tb.dispatchEvent(new Event('input', {{bubbles: true}}));
  }}
  const kids = document.querySelector('tp-yt-paper-radio-button[name=VIDEO_MADE_FOR_KIDS_NOT_MFK]');
  if (kids && !kids.hasAttribute('checked')) {{ kids.click(); }}
  await sleep(400);
  const next = document.querySelector('#next-button');
  if (next) next.click();
  await sleep(1200);
  const next2 = document.querySelector('#next-button');
  if (next2) next2.click();
  await sleep(2000);
  const next3 = document.querySelector('#next-button');
  if (next3) next3.click();
  await sleep(2000);
  const unl = document.querySelector('tp-yt-paper-radio-button[name=UNLISTED]');
  if (unl) unl.click();
  await sleep(600);
  const done = document.querySelector('#done-button');
  if (done) done.click();
  await sleep(4000);
  const open2 = document.querySelector('ytcp-uploads-dialog');
  const visible = open2 && open2.offsetHeight > 0;
  return JSON.stringify({{
    title: tb ? tb.textContent : null,
    unlisted: unl ? (unl.hasAttribute('checked') || unl.getAttribute('aria-checked') === 'true') : 'missing',
    dialogStillOpen: !!visible,
    videoId: dlg ? dlg.videoId : null
  }});
}}'''
    open(f'{d}/details.js', 'w', encoding='utf-8').write(det)
    meta = {'did': did, 'n': name, 'size': size, 'chunks': chunks}
    json.dump(meta, open(meta_p, 'w', encoding='utf-8'), ensure_ascii=False)
    return meta

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'record':
        did, vid = sys.argv[2], sys.argv[3]
        state[did]['yt'] = vid
        state[did]['status'] = 'done'
        json.dump(state, open(f'{SITE}/batch-state.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        yt = json.load(open(f'{SITE}/youtube-ids.json', encoding='utf-8'))
        yt[did] = vid
        json.dump(yt, open(f'{SITE}/youtube-ids.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        done = sum(1 for s in state.values() if s['status'] == 'done')
        print(f'recorded {did} -> {vid}; done={done}/113')
    elif mode == 'prep':
        n = int(sys.argv[2])
        pend = [k for k, v in state.items() if v['status'] == 'pending'][:n]
        for did in pend:
            m = prep(did)
            print(json.dumps({'did': did, 'n': m['n'], 'MB': round(m['size']/1e6, 1), 'chunks': len(m['chunks'])}, ensure_ascii=False))
