#!/usr/bin/env python3
"""Stage creator-site video uploads; no publish or submit-for-review command.
Default stage invocation is a local plan. Live browser changes require --execute.
"""
from __future__ import annotations
import argparse, hashlib, json, re, subprocess, sys, time
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
DOM = (HERE / 'stage_upload_dom.js').read_text()
PLATFORMS = {
    'wechat': ('channels.weixin.qq.com', 'https://channels.weixin.qq.com/platform/post/create'),
    'douyin': ('creator.douyin.com', 'https://creator.douyin.com/creator-micro/content/upload'),
    'bilibili': ('member.bilibili.com', 'https://member.bilibili.com/platform/upload/video/frame'),
    'xiaohongshu': ('creator.xiaohongshu.com', 'https://creator.xiaohongshu.com/publish/publish'),
}

class StageError(Exception):
    pass

def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''): h.update(block)
    return h.hexdigest()

def safe_url(url, platform):
    u = urlsplit(url)
    if u.scheme != 'https' or u.hostname != PLATFORMS[platform][0] or u.username or u.password or u.port not in (None, 443) or u.query or u.fragment:
        raise StageError(f'Unexpected creator-site URL for {platform}')
    return url

def load_plan(path, selected=None):
    path = Path(path).resolve()
    config = json.loads(path.read_text())
    video = Path(config['video']).expanduser()
    if not video.is_absolute(): video = path.parent / video
    video = video.resolve()
    if not video.is_file() or video.suffix.lower() not in ('.mp4', '.mov'):
        raise StageError('Video must be an existing MP4/MOV file')
    digest = sha256(video)
    if config.get('video_sha256') and config['video_sha256'] != digest:
        raise StageError('Video SHA256 differs from manifest')
    platforms = config.get('platforms', {})
    if not isinstance(platforms, dict) or not platforms or set(platforms) - PLATFORMS.keys(): raise StageError('Unknown or missing platforms')
    jobs = []
    for name, spec in platforms.items():
        if selected and name not in selected: continue
        if not isinstance(spec, dict): raise StageError('Each platform must be an object')
        if not isinstance(spec.get('overwrite_existing', False), bool): raise StageError('overwrite_existing must be a JSON boolean')
        cover = Path(spec['cover']).expanduser()
        if not cover.is_absolute(): cover = path.parent / cover
        cover = cover.resolve()
        if not cover.is_file() or cover.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
            raise StageError(f'Cover file missing/unsupported: {name}')
        title, description = spec.get('title', ''), spec.get('description', '')
        if not isinstance(title, str) or not isinstance(description, str): raise StageError('Text must be strings')
        selectors = spec.get('selectors', {})
        if not isinstance(selectors, dict) or any(not isinstance(v, str) for v in selectors.values()):
            raise StageError('Selectors must be an object of CSS strings')
        jobs.append(dict(platform=name, host=PLATFORMS[name][0],
                         url=safe_url(spec.get('url', PLATFORMS[name][1]), name),
                         cover=str(cover), cover_sha256=sha256(cover), title=title,
                         description=description, selectors=selectors,
                         overwrite=bool(spec.get('overwrite_existing', False)),
                         ready_pattern=spec.get('ready_pattern', '上传成功|上传完成|处理完成'),
                         timeout_seconds=min(max(int(spec.get('timeout_seconds', 1800)), 1), 3600)))
    if not jobs: raise StageError('No selected platforms in manifest')
    if not isinstance(config.get('reference_only', False), bool): raise StageError('reference_only must be boolean')
    return dict(manifest=str(path), reference_only=config.get('reference_only', False), video=str(video), video_sha256=digest,
                video_bytes=video.stat().st_size, jobs=jobs, mode='local_plan_only')

def required_mapping(job, step="all"):
    names = []
    if step in ('all', 'video'): names += ['video', 'upload_ready']
    if step in ('all', 'cover'): names += ['cover', 'cover_ready']
    if step in ('all', 'metadata'):
        if job['title']: names.append('title')
        if job['description']: names.append('description')
    missing = [n for n in names if not job['selectors'].get(n)]
    if missing: raise StageError('Current-page CSS mapping required: ' + ', '.join(missing))

class CDPBrowser:
    def __init__(self, endpoint):
        u = urlsplit(endpoint)
        if u.scheme not in ('http', 'https', 'ws', 'wss') or u.hostname not in ('localhost', '127.0.0.1', '::1'):
            raise StageError('Use an existing local CDP endpoint; remote endpoints are not accepted')
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        try: self.browser = self.pw.chromium.connect_over_cdp(endpoint, timeout=15000)
        except BaseException:
            self.pw.stop(); raise
    def pages(self):
        return [p for c in self.browser.contexts for p in c.pages]
    def select(self, job, open_missing=False):
        pages = [p for p in self.pages() if urlsplit(p.url).hostname == job['host']]
        if len(pages) > 1: raise StageError('Multiple matching tabs: close duplicates or select one manually')
        if pages: return pages[0]
        if not open_missing: raise StageError('No existing creator tab; open/login manually or use --open-missing')
        contexts = self.browser.contexts
        if len(contexts) != 1: raise StageError('Ambiguous browser profile/context')
        page = contexts[0].new_page(); page.goto(job['url'], wait_until='domcontentloaded', timeout=30000)
        return page
    def dom(self, page, host, context):
        if urlsplit(page.url).scheme != 'https' or urlsplit(page.url).hostname != host:
            raise StageError('Page changed origin; stopping')
        return page.evaluate(DOM, context)
    def upload(self, page, host, selector, path, overwrite=False):
        info = self.dom(page, host, dict(op='file-info', selector=selector))
        if info['files']:
            if any(x['name'] == Path(path).name and x['size'] == Path(path).stat().st_size for x in info['files']):
                return 'existing_selection_matches'
            if not overwrite: raise StageError('Existing different file selection preserved')
        page.locator(selector).set_input_files(path, timeout=15000)
        return 'file_input_set'
    def screenshot(self, page, path):
        page.screenshot(path=str(path), full_page=False)
        return str(path)
    def close(self):
        # Disconnect the client. Do NOT browser.close(), context.close(), or page.close().
        self.pw.stop()

class MacChromeBrowser:
    def __init__(self, pid):
        if sys.platform != 'darwin': raise StageError('--chrome-pid requires macOS')
        self.pid = int(pid)
        if self.pid <= 0: raise StageError('Invalid Chrome PID')
    def call(self, op, **kw):
        command = dict(op=op, pid=self.pid, **kw)
        p = subprocess.run(['osascript', '-l', 'JavaScript', str(HERE/'chrome_stage_bridge.js'),
                            json.dumps(command, ensure_ascii=False)], text=True, capture_output=True, timeout=45)
        if p.returncode: raise StageError(p.stderr.strip()[-900:])
        try: return json.loads(p.stdout)
        except ValueError: raise StageError('Browser bridge returned invalid JSON')
    def select(self, job, open_missing=False):
        all_pages = self.call('list')
        if len({p['window'] for p in all_pages}) > 1:
            raise StageError('Mac fallback requires one Chrome window; use CDP for multiple windows')
        pages = [p for p in all_pages if urlsplit(p['url']).hostname == job['host']]
        if len(pages) > 1: raise StageError('Multiple matching Chrome tabs; leave one target tab')
        if pages: return pages[0]
        if not open_missing: raise StageError('No matching Chrome tab; native WeChat login is not a Chrome session')
        page = self.call('open', url=job['url'])
        return page
    def dom(self, page, host, context):
        return self.call('dom', window=page['window'], tab=page['tab'], host=host,
                         domFile=str(HERE/'stage_upload_dom.js'), context=context)
    def upload(self, page, host, selector, path, overwrite=False):
        info = self.dom(page, host, dict(op='file-info', selector=selector))
        if info['files']:
            if any(x['name'] == Path(path).name and x['size'] == Path(path).stat().st_size for x in info['files']):
                return 'existing_selection_matches'
            if not overwrite: raise StageError('Existing different file selection preserved')
        self.call('focus', window=page['window'], tab=page['tab'])
        self.dom(page, host, dict(op='file-click', selector=selector, overwrite=overwrite))
        self.call('choose-file', window=page['window'], tab=page['tab'], path=str(Path(path).resolve()))
        info = self.dom(page, host, dict(op='file-info', selector=selector))
        if not any(x['name'] == Path(path).name for x in info['files']):
            raise StageError('File selection not visible; stop instead of repeating blind keystrokes')
        return 'file_input_selected'
    def screenshot(self, page, path):
        return None  # Agent should observe the actual window; no claim of screenshot review.
    def close(self):
        pass

def wait_evidence(browser, page, host, selector, timeout, pattern=None):
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        last = browser.dom(page, host, dict(op='evidence', selector=selector, pattern=pattern))
        if last.get('visible') and last.get('matched'): return last
        time.sleep(min(2, max(0, deadline-time.monotonic())))
    raise StageError('Visible completion evidence did not appear: ' + selector)

def stage_one(browser, plan, job, output_dir, open_missing=False, step="all", on_progress=None):
    required_mapping(job, step)  # Reject incomplete mappings before initiating an upload.
    page = browser.select(job, open_missing)
    before = browser.dom(page, job['host'], dict(op='inspect'))
    if before['login_prompt']: raise StageError('Login needed; use user login/QR, do not obtain cookies')
    result = dict(platform=job['platform'], before=before, fields={}, publish_action_performed=False, server_publication_state='not_checked')
    s = job['selectors']
    def checkpoint():
        if on_progress: on_progress(result)
    checkpoint()
    if step in ('all', 'video'):
        present = browser.dom(page, job['host'], dict(op='evidence', selector=s['existing_video'])) if s.get('existing_video') else {}
        if present.get('visible'):
            result['video'] = 'existing_video_preserved_identity_requires_visual_check'
        else:
            result['video'] = browser.upload(page, job['host'], s['video'], plan['video'], job['overwrite'])
        checkpoint()
        result['upload_evidence'] = wait_evidence(browser, page, job['host'], s['upload_ready'],
                                                job['timeout_seconds'], job['ready_pattern'])
        checkpoint()
    if step in ('all', 'metadata'):
        for name in ['title', 'description']:
            if job[name]:
                result['fields'][name] = browser.dom(page, job['host'],
                    dict(op='field', selector=s[name], value=job[name], overwrite=job['overwrite']))
                checkpoint()
    if step in ('all', 'cover'):
        old_cover = browser.dom(page, job['host'], dict(op='evidence', selector=s['existing_cover'])) if s.get('existing_cover') else {}
        if old_cover.get('visible') and not job['overwrite']:
            result['cover'] = 'existing_cover_preserved_requires_visual_check'
        else:
            result['cover'] = browser.upload(page, job['host'], s['cover'], job['cover'], job['overwrite'])
            if s.get('cover_confirm'):
                browser.dom(page, job['host'], dict(op='cover-confirm', selector=s['cover_confirm']))
        checkpoint()
        result['cover_evidence'] = wait_evidence(browser, page, job['host'], s['cover_ready'], 15)
    result['after'] = browser.dom(page, job['host'], dict(op='inspect'))
    result['screenshot'] = browser.screenshot(page, output_dir/(job['platform']+'.png'))
    result['state'] = step+'_staged_visible_evidence_manual_review_and_publish_pending'
    result['actual_visual_review'] = False
    result['persistence_verified'] = False
    checkpoint()
    return result

def make_browser(args):
    if args.cdp: return CDPBrowser(args.cdp)
    if args.chrome_pid: return MacChromeBrowser(args.chrome_pid)
    raise StageError('Choose an existing --cdp endpoint or explicit --chrome-pid')

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['plan', 'inspect', 'stage'])
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--platform', action='append', choices=sorted(PLATFORMS))
    connection = parser.add_mutually_exclusive_group()
    connection.add_argument('--cdp'); connection.add_argument('--chrome-pid', type=int)
    parser.add_argument('--step', choices=['all', 'video', 'metadata', 'cover'], default='all')
    parser.add_argument('--execute', action='store_true', help='Explicitly enable staging browser changes')
    parser.add_argument('--open-missing', action='store_true', help='Open missing creator pages in the existing profile')
    parser.add_argument('--output-dir', type=Path)
    args = parser.parse_args(argv)
    plan = load_plan(args.manifest, args.platform)
    if args.command == 'plan' or (args.command == 'stage' and not args.execute):
        print(json.dumps(plan, ensure_ascii=False, indent=2)); return 0
    if args.command == 'stage' and plan['reference_only']:
        raise StageError('Reference-only manifest: uploading this completed/cancelled batch is disabled')
    output = args.output_dir or args.manifest.resolve().parent/'upload-evidence'
    output.mkdir(parents=True, exist_ok=True)
    report = dict(video_sha256=plan['video_sha256'], publish_action_performed=False, server_publication_state='not_checked', platforms=[],
                  actual_visual_review=False, run_mode=args.command)
    browser = make_browser(args)
    try:
        for job in plan['jobs']:
            try:
                if args.command == 'inspect':
                    page = browser.select(job, False)  # Inspect never opens new tabs.
                    item = dict(platform=job['platform'], inspection=browser.dom(page, job['host'], dict(op='inspect')))
                else:
                    def progress(data):
                        (output/(job['platform']+'-checkpoint.json')).write_text(json.dumps(data, ensure_ascii=False, indent=2))
                    item = stage_one(browser, plan, job, output, args.open_missing, args.step, progress)
                report['platforms'].append(item)
            except Exception as e:
                report['platforms'].append(dict(platform=job['platform'], state='blocked', error=str(e), publish_action_performed=False, server_publication_state='not_checked'))
            (output/'status.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
    except KeyboardInterrupt:
        report['cancelled'] = True
        (output/'status.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
        return 130
    finally: browser.close()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if any(x.get('state')=='blocked' for x in report['platforms']) else 0

if __name__ == '__main__':
    try: raise SystemExit(main())
    except (StageError, KeyError, ValueError, OSError) as e:
        print('ERROR: '+str(e), file=sys.stderr); raise SystemExit(2)
