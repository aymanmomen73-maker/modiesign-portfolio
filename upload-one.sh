#!/bin/bash
# usage: upload-one.sh <lease> <did> <chunk1,chunk2,...>
L=$1; DID=$2; CHUNKS=$3
D=/downloads/batch/$DID
RES=/tmp/upres.tsv
fail() { echo -e "$DID\t\tFAIL:$1" >> $RES; echo "FAIL $DID $1"; exit 0; }

OPEN=$(tools cloud_browser execute-js --lease-id $L --tab-id 1 --script "
{
  const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
  const vis=(e)=>!!e&&e.offsetHeight>0;
  const dlgOpen=()=>{const d=document.querySelector('ytcp-uploads-dialog');return d&&/إفلاتها هنا|لتحميل الفيديوهات/.test(d.textContent);};
  const closeB=[...document.querySelectorAll('ytcp-button')].find(b=>/إغلاق|تم/.test(b.textContent)&&vis(b));
  if (closeB) { closeB.click(); await sleep(1000); }
  if (!document.getElementById('tmpStage')) {
    const i=document.createElement('input'); i.type='file'; i.id='tmpStage';
    i.style.cssText='position:fixed;left:8px;top:8px;width:220px;height:44px;z-index:2147483647;background:#fff';
    document.body.appendChild(i);
  }
  window._chunks=[];
  if (!dlgOpen()) {
    const cr=[...document.querySelectorAll('ytcp-button')].find(b=>/إنشاء/.test(b.textContent)&&vis(b));
    if (cr) { cr.click(); }
    let item=null;
    for (let k=0;k<20;k++) {
      await sleep(400);
      item=[...document.querySelectorAll('tp-yt-paper-item')].find(e=>/تحميل فيديوهات/.test(e.textContent)&&vis(e));
      if (item) break;
    }
    if (item) { item.click(); }
    for (let k=0;k<110;k++) {
      await sleep(400);
      if (dlgOpen()) break;
    }
  }
  return dlgOpen()?'ready':'no-dialog';
}" --json 2>/dev/null | jq -r '.content // .')
[ "$OPEN" = "ready" ] || fail dialog

REF=$(tools cloud_browser read-page --lease-id $L --tab-id 1 --json 2>/dev/null | jq -r '.content // .' | grep -o 'button "Choose File"[^[]*\[ref=n[0-9]\+\]' | grep -o 'n[0-9]\+' | head -1)
[ -n "$REF" ] || fail noref

TR=''
IFS=',' read -ra PARTS <<< "$CHUNKS"
for CH in "${PARTS[@]}"; do
  UP=$(tools cloud_browser upload-file --lease-id $L --tab-id 1 --ref $REF --file-path $D/$CH --json 2>/dev/null | jq -r '.loaded_size // 0')
  [ "$UP" != "0" ] || fail upload-$CH
  TR=$(tools cloud_browser execute-js --lease-id $L --tab-id 1 --script-file $D/transfer.js --json 2>/dev/null | jq -r '.content // .')
done
echo "$TR" | grep -q moved || fail transfer:$TR

DET=$(tools cloud_browser execute-js --lease-id $L --tab-id 1 --script-file $D/details.js --json 2>/dev/null | jq -r '.content // .')
VID=$(echo "$DET" | jq -r '.videoId // empty' 2>/dev/null)
OPEN2=$(echo "$DET" | jq -r '.dialogStillOpen' 2>/dev/null)
UNL=$(echo "$DET" | jq -r '.unlisted' 2>/dev/null)
if [ -n "$VID" ] && [ "$OPEN2" = "false" ] && [ "$UNL" = "true" ]; then
  echo -e "$DID\t$VID\tOK" >> $RES
  echo "OK $DID -> $VID"
else
  fail "details:$DET"
fi
