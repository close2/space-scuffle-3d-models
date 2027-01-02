# Flow video jobs for audio/tools/flow_run.py (a tab of its own, the kit's Flow lock): one picture as the FIRST FRAME of a
# video, through Flow's /animate command. Adapted from flow/clips_v2.py (first tab, browser downloads) and flow/kf_own_tab.py.
# Run through kit/flow.sh <slug> video. Exec'd with `page` in scope.
# Env: JOBS = JSON {name: {"start": png, "prompt": str}}; OUTDIR = where <name>.mp4 goes; LOG = log.md; ONLY optional;
#      FLOW_DRY=1 sets everything up, prints the settings and the credit line, takes a screenshot and does NOT generate.
# A generation that was paid for is remembered in <name>.thumb: a rerun only downloads it, it never generates again.
import json, os, time, hashlib, shutil, re, subprocess
import numpy as np
from PIL import Image
PROJECT = os.environ["FLOW_PROJECT_URL"].rstrip('/')
J = json.load(open(os.environ['JOBS'])); OUT = os.environ['OUTDIR']; LOG = os.environ['LOG']
DRY = os.environ.get('FLOW_DRY') == '1'
UP = os.path.join(OUT, '_upload'); os.makedirs(UP, exist_ok=True)
only = os.environ.get('ONLY')
names = [n for n in J if not os.path.exists(os.path.join(OUT, n + '.mp4'))]
if only: names = [n for n in names if n in only.split(',')]
GOAL = '[aria-label="Describe your goal, @ to add media, / for direct prompting"]'
THUMB = 'img[alt="Generated video thumbnail"]'
sha = lambda path: hashlib.sha256(open(path, 'rb').read()).hexdigest()

def upname(path):
    dst = os.path.join(UP, f"{os.path.basename(path)[:-4]}_{sha(path)[:8]}.png")
    if not os.path.exists(dst): shutil.copyfile(path, dst)
    return dst

def open_page(url, ready):
    for attempt in range(4):
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            page.locator(ready).first.wait_for(timeout=60000)
            page.wait_for_timeout(3000)
            return
        except Exception:
            if attempt == 3: raise
            time.sleep(15)

def thumbs():
    return [s.split('=')[0] for s in page.locator(THUMB).evaluate_all("els=>els.map(e=>e.getAttribute('src')||'')") if s]

def settled_thumbs():
    # The grid comes several seconds after the page; two equal readings 6 s apart count as the full list.
    last = None
    for _ in range(10):
        page.wait_for_timeout(6000)
        now = thumbs()
        if now == last: return now
        last = now
    return last

def pick(slot, path):
    fn = os.path.basename(path)
    page.get_by_role("button", name=slot, exact=True).click(); page.wait_for_timeout(1500)
    page.get_by_role("textbox", name="Search assets").fill(fn[:-4]); page.wait_for_timeout(2500)
    opt = page.get_by_role("option", name=re.compile("^" + re.escape(fn) + "( Image)?$"))
    if opt.count() == 0:
        with page.expect_file_chooser() as fc:
            page.get_by_role("button", name="Upload media").click()
        fc.value.set_files(path)
        t0 = time.time()
        while opt.count() == 0:
            if time.time() - t0 > 180: raise RuntimeError("upload of %s did not finish" % fn)
            page.wait_for_timeout(2000)
    opt.first.click(); page.wait_for_timeout(1500)
    if page.get_by_role("button", name="Add to prompt").count():
        page.get_by_role("button", name="Add to prompt").click(); page.wait_for_timeout(1500)

def animate_mode():
    # Returns the credit line of the settings panel. Raises when the page has no /animate or no Start slot: then Flow
    # cannot take a first frame, and the job stops instead of falling back to an ingredient.
    if page.get_by_role("button", name="Remove command").count():
        page.get_by_role("button", name="Remove command").click(); page.wait_for_timeout(800)
    if page.get_by_role("button", name="Clear prompt").count():
        page.get_by_role("button", name="Clear prompt").click(); page.wait_for_timeout(800)
    page.locator(GOAL).click()
    page.wait_for_timeout(400); page.keyboard.type("/"); page.wait_for_timeout(1500)
    if DRY: print('note commands:', [t for t in page.locator('.cdk-overlay-container').inner_text().split('\n') if t.startswith('/')], flush=True)
    page.get_by_text("/animate", exact=True).click(); page.wait_for_timeout(1500)
    st = page.locator('button[aria-label="Settings trigger"]:visible')
    s = st.inner_text().replace('\n', ' ')
    print('note settings:', s, flush=True)
    if 'x1' not in s: raise RuntimeError('settings not x1: ' + s)
    st.click(); page.wait_for_timeout(1200)
    ov = page.locator('.cdk-overlay-container')
    if DRY: print('note settings panel:', ov.inner_text().replace('\n', ' | ')[:600], flush=True)
    ov.get_by_text("720p", exact=True).click(); page.wait_for_timeout(500)
    txt = ov.inner_text()
    page.keyboard.press("Escape"); page.wait_for_timeout(600)
    m = re.search(r'Generating will use (\d+) credits?', txt)
    if not m: raise RuntimeError('no credit line: ' + txt[-120:])
    print('credit cost of this video:', m.group(1), '| settings:', st.inner_text().replace('\n', ' '), flush=True)
    if int(m.group(1)) > int(os.environ.get('FLOW_MAX_CREDITS', '12')): raise RuntimeError('costs more than FLOW_MAX_CREDITS: ' + m.group(0))
    if page.get_by_role("button", name="Start", exact=True).count() != 1: raise RuntimeError('no Start frame slot: Flow cannot take a first frame here')
    return m.group(0), st.inner_text().replace('\n', ' ')

def first_frame_diff(mp4, png):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', 'select=eq(n\\,0),scale=160:90', '-frames:v', '1',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    f0 = np.frombuffer(raw, np.uint8).reshape(90, 160, 3).astype(float)
    kf = np.asarray(Image.open(png).convert('RGB').resize((160, 90)), float)
    return float(np.abs(f0 - kf).mean())

def generate(n, c, t0):
    open_page(PROJECT, GOAL)
    seen = set(settled_thumbs())
    cost, st = animate_mode()
    pick("Start", upname(c['start']))
    page.locator('[aria-label="Describe the video"]').click()
    page.keyboard.insert_text(c['prompt']); page.wait_for_timeout(600)
    page.screenshot(path=os.path.join(UP, n + '_ready.png'))
    if DRY:
        print('note dry run: ready, not generated;', len(seen), 'videos in the project', flush=True)
        return None
    seen |= set(thumbs())
    page.get_by_role("button", name="Start generation").click()
    page.wait_for_timeout(4000)
    page.screenshot(path=os.path.join(UP, n + '_submitted.png'))
    while True:
        page.wait_for_timeout(10000)
        fresh = [t for t in thumbs() if t not in seen]
        if fresh: break
        body = page.inner_text('body')
        if 'reached your usage limit' in body: raise RuntimeError('Flow usage limit reached: stop using Flow')
        if page.get_by_text('Something went wrong. Please try again.').count(): raise RuntimeError('Flow refused the request: something went wrong')
        if time.time() - t0 > 900: raise RuntimeError("no new video after 900 s")
    page.wait_for_timeout(6000)
    if len(fresh) > 1: raise RuntimeError('%d new video tiles, cannot tell which is this clip' % len(fresh))
    open(os.path.join(OUT, n + '.thumb'), 'w').write(fresh[0] + '\n' + cost + ' | ' + st + '\n')
    return fresh[0]

# Lets the page fetch the original for its download, but swallows the save: the download folder is one setting for the
# whole shared Chrome (see kf_own_tab.py).
SWALLOW = """()=>{ if(window.__noSave) return; window.__noSave=true; const c=HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click=function(){ if(this.download||/^(blob|data):/.test(this.href)) return; return c.call(this) } }"""

def fetch(thumb, dst):
    open_page(PROJECT, GOAL)
    img = page.locator(f'{THUMB}[src^="{thumb}"]')
    img.first.wait_for(timeout=90000)
    page.evaluate(SWALLOW)
    urls = []
    on = lambda r: urls.append((r.url, r.headers.get('content-type', ''))) if ('flow-content.google' in r.url or r.headers.get('content-type', '').startswith('video/')) else None
    page.on('response', on)
    img.first.click(); page.wait_for_timeout(4000)
    page.screenshot(path=dst[:-4] + '_open.png')
    page.get_by_role("button", name="Download media").click(); page.wait_for_timeout(1500)
    items = page.get_by_role("menuitem").evaluate_all("e=>e.map(x=>x.textContent.trim())")
    print('note download menu:', items, flush=True)
    before = len(urls)
    page.get_by_role("menuitem", name=re.compile("720p")).first.click()
    t0 = time.time()
    while len(urls) == before and time.time() - t0 < 120: page.wait_for_timeout(1000)
    page.remove_listener('response', on)
    cand = [u for u, ct in urls[before:]] or [u for u, ct in urls if ct.startswith('video/') or '/video/' in u]
    if not cand: raise RuntimeError('no video address seen; responses: %r' % [u[:80] for u, _ in urls][-5:])
    print('note video address:', cand[-1][:90], flush=True)
    subprocess.run(['curl', '-sSf', '--retry', '4', '--retry-all-errors', '-m', '300', '-o', dst, cand[-1]], check=True)
    if os.path.getsize(dst) == 0: os.remove(dst); raise RuntimeError('empty download')

for n in names:
    c = J[n]; t0 = time.time()
    try:
        tf = os.path.join(OUT, n + '.thumb')
        thumb = open(tf).read().split('\n')[0] if os.path.exists(tf) else generate(n, c, t0)
        if thumb is None: continue
        dst = os.path.join(OUT, n + '.mp4')
        fetch(thumb, dst)
        diff = first_frame_diff(dst, c['start'])
        if diff > 8:
            os.replace(dst, dst[:-4] + '.suspect.mp4'); raise RuntimeError('download does not start on the start picture (%.1f)' % diff)
        with open(LOG, 'a') as f:
            f.write(f"{n}.mp4 | Flow /animate, start frame {os.path.basename(c['start'])} | {open(tf).read().split(chr(10))[1]} | {int(time.time()-t0)}s | {thumb}\n")
        print('done', n, int(time.time() - t0), 'first frame diff %.1f' % diff, flush=True)
    except Exception as ex:
        print('FAIL', n, repr(ex)[:400], flush=True)
        try: page.screenshot(path=os.path.join(UP, n + '_fail.png'))
        except Exception as shot: print('no screenshot:', repr(shot)[:100], flush=True)
print('ALL_DONE', flush=True)
