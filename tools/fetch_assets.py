#!/usr/bin/env python3
"""Download the Space 360 source assets listed in assets/manifest.json and verify each one.

Every file is saved under assets/<path> only if its SHA-256 and byte size match the manifest.
HTML error pages, short downloads and wrong checksums are rejected, never saved.
A verified file that is already there is skipped, so the script can be re-run safely.

  python3 tools/fetch_assets.py                 # everything, in batches of 8
  python3 tools/fetch_assets.py --only Maps/2k_earth_daymap.jpg Maps/2k_moon.jpg
  python3 tools/fetch_assets.py --group Maps --batch 4

Writes assets/fetch-report.json (verified, failed with reason, counts). Exit code 1 if anything failed.
"""
import argparse, hashlib, json, os, sys, tempfile, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'assets')
UA = 'space360-asset-fetch/1.0 (+https://github.com/yct4792-cpu/space-360)'
TRANSIENT = {408, 425, 429, 500, 502, 503, 504}


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def looks_like_html(head, ctype):
    if ctype and ('text/html' in ctype or 'application/xhtml' in ctype):
        return True
    s = head.lstrip()[:64].lower()
    return s.startswith(b'<!doctype') or s.startswith(b'<html') or s.startswith(b'<?xml') and b'<html' in head[:512].lower()


def download(entry, timeout, tries):
    """Return (ok, reason). On success the verified file is in place."""
    dest = os.path.join(ASSETS, entry['path'])
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    last = 'not tried'
    for attempt in range(1, tries + 1):
        tmp = None
        try:
            req = urllib.request.Request(entry['url'], headers={'User-Agent': UA, 'Accept': '*/*'})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                ctype = r.headers.get('Content-Type', '')
                fd, tmp = tempfile.mkstemp(dir=os.path.dirname(dest), prefix='.part-')
                h = hashlib.sha256(); n = 0; head = b''
                with os.fdopen(fd, 'wb') as f:
                    for chunk in iter(lambda: r.read(1 << 20), b''):
                        if len(head) < 1024:
                            head += chunk[:1024 - len(head)]
                        h.update(chunk); n += len(chunk); f.write(chunk)
            if looks_like_html(head, ctype):
                raise ValueError(f'got an HTML page ({ctype or "no type"}), not the file')
            if n != entry['bytes']:
                raise ValueError(f'size {n} bytes, expected {entry["bytes"]}')
            if h.hexdigest() != entry['sha256']:
                raise ValueError(f'SHA-256 {h.hexdigest()} does not match the manifest')
            os.replace(tmp, dest); tmp = None
            return True, 'downloaded'
        except urllib.error.HTTPError as e:
            last = f'HTTP {e.code} {e.reason}'
            if e.code not in TRANSIENT:
                return False, last
        except ValueError as e:           # wrong content: retrying the same URL will not fix it
            return False, str(e)
        except Exception as e:            # network errors and timeouts: retry
            last = f'{type(e).__name__}: {e}'
        finally:
            if tmp and os.path.exists(tmp):
                os.remove(tmp)
        time.sleep(min(30, 2 ** attempt))
    return False, last + f' (after {tries} tries)'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--only', nargs='*', help='paths from the manifest')
    ap.add_argument('--group', choices=['Maps', 'Lunar', 'Images'])
    ap.add_argument('--batch', type=int, default=8, help='files per batch')
    ap.add_argument('--pause', type=float, default=2.0, help='seconds between batches')
    ap.add_argument('--timeout', type=float, default=120)
    ap.add_argument('--tries', type=int, default=4)
    a = ap.parse_args()

    man = json.load(open(os.path.join(ASSETS, 'manifest.json')))
    todo = man['assets']
    if a.only:
        want = set(a.only); todo = [e for e in todo if e['path'] in want]
        missing = want - {e['path'] for e in todo}
        if missing:
            sys.exit('not in the manifest: ' + ', '.join(sorted(missing)))
    if a.group:
        todo = [e for e in todo if e['group'] == a.group]

    report = {'verified': [], 'failed': {}, 'skipped_already_verified': 0}
    for i in range(0, len(todo), a.batch):
        for e in todo[i:i + a.batch]:
            dest = os.path.join(ASSETS, e['path'])
            if os.path.exists(dest):
                if os.path.getsize(dest) == e['bytes'] and sha256_of(dest) == e['sha256']:
                    report['verified'].append(e['path']); report['skipped_already_verified'] += 1
                    continue
                os.replace(dest, dest + '.mismatch')      # keep it aside for inspection, never silently overwrite
            ok, why = download(e, a.timeout, a.tries)
            print(('OK   ' if ok else 'FAIL ') + e['path'] + ('' if ok else '  ' + why), flush=True)
            if ok:
                report['verified'].append(e['path'])
            else:
                report['failed'][e['path']] = {'url': e['url'], 'reason': why}
        if i + a.batch < len(todo):
            time.sleep(a.pause)

    # the report always describes the whole manifest, not just this run
    def good(e):
        f = os.path.join(ASSETS, e['path'])
        return os.path.exists(f) and os.path.getsize(f) == e['bytes'] and sha256_of(f) == e['sha256']
    allv = [e['path'] for e in man['assets'] if good(e)]
    out = {'checked_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'manifest_count': len(man['assets']),
           'verified_count': len(allv), 'verified': allv, 'failed': report['failed']}
    json.dump(out, open(os.path.join(ASSETS, 'fetch-report.json'), 'w'), indent=1)
    print(f"\nverified {len(allv)} of {len(man['assets'])} files; failed this run: {len(report['failed'])}")
    for p, f in report['failed'].items():
        print(f'  {p}: {f["reason"]}')
    sys.exit(1 if report['failed'] else 0)


if __name__ == '__main__':
    main()
