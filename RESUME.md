# MODiesign YouTube mirror: daily batch handoff (updated Nov 28 2026)
State: see batch-state.json (status done/pending) and youtube-ids.json. 17/113 done at commit after d2dd80d.
Build: `python3 build.py` (reads catalog.json + youtube-ids.json, writes index.html). Verified reproducible (identical output).
Scripts in repo: prep.py (expects repo at /downloads/modi-site and batches in /downloads/batch), upload-one.sh (tools box; copy to /tmp/upload-one.sh; needs config-h saving-browser lease, tab 1 on Studio /videos/upload).
Daily run (max 5 uploads, UNLISTED, exact catalog title, no description; no new logos on client assets):
1. Acquire config-h lease --save-cookies (if busy, wait; never use another config to sign in). Open https://studio.youtube.com/channel/UCy8_M47-cteKFEtxKEN8-0A/videos/upload
2. Reconcile first: read /videos/upload and /videos/short lists; record any pending title already present.
3. `python3 prep.py prep 5`; per clip in tools box: `/tmp/upload-one.sh LEASE DID src.mp4` (chunks list for >22MB clips, see meta.json); `python3 prep.py record DID YTID`.
4. Verify list shows exact title + unlisted. Release lease, report outcome.
5. `python3 build.py`, commit, push (vault login "GitHub CLI device token (aymanmomen73-maker, public_repo, not a password)" via `tools vault write-file` -> file is in the workspace box; use inside the push command, mask, delete).
6. Browser-verify inline playback on https://aymanmomen73-maker.github.io/modiesign-portfolio/ : click-at on the card (css pixels), list-frames shows youtube-nocookie embed, execute-js in the frame: video.currentTime advancing, not paused.
Stop on any cap warning or verification/identity prompt (user chose to wait, never verify). Do not run 03:30 +/- 2h (news). Do not start if the channel worker holds the lease.
Gotchas: Studio count of "Top Laser" clips are client work; mirrors only, no overlays. help-gate: read tools help for execute-js/upload-file/click-at before first use.
