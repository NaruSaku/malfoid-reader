#!/usr/bin/env python3
"""Route verified comic images to Workers Static Assets for a Pages deployment."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'
CATALOGUE_HEADER = 'window.MALFOID = '


def image_fields(comic):
    yield comic, 'thumbnail'
    yield comic, 'preview'
    for chapter in comic['chapters']:
        yield chapter, 'thumbnail'
        for page in (*chapter['pages'], *chapter.get('inserts', [])):
            yield page, 'src'


def verify_remote(item):
    url, expected_hash = item
    request = Request(url, headers={'User-Agent': 'MalfoidReader/1.0'})
    with urlopen(request, timeout=20) as response:
        if response.status != 200 or response.geturl() != url or response.headers.get_content_type() != 'image/webp':
            raise ValueError(f'Expected a WebP image at {url}.')
        if sha256(response.read()).hexdigest() != expected_hash:
            raise ValueError(f'The published image bytes differ from the approved export: {url}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exclude-list', type=Path,
                        help='Write paths to omit from the Pages artifact after verifying their remote copies.')
    args = parser.parse_args()
    config = json.loads((ROOT / 'static-media.json').read_text(encoding='utf-8'))
    origins = config.get('comicBaseUrls', {})
    catalog_path = SITE / 'catalog.js'
    current = catalog_path.read_text(encoding='utf-8')
    catalog = json.loads(current.removeprefix(CATALOGUE_HEADER).strip().removesuffix(';'))
    verified = {}
    routed = set()
    for comic in catalog['comics']:
        migrated = config['comics'].get(comic['id'], {})
        if not migrated:
            continue
        origin = origins.get(comic['id'], config['publicBaseUrl'])
        if not re.fullmatch(r'https://[a-z0-9-]+\.[a-z0-9-]+\.workers\.dev', origin):
            raise ValueError(f'Expected a Workers Static Assets hostname for {comic["id"]}.')
        for item, field in image_fields(comic):
            relative = item[field]
            if relative not in migrated:
                continue
            digest = migrated[relative]
            if not re.fullmatch(r'comics/(?:[a-z0-9-]+/)+[a-z0-9-]+\.webp', relative) or not re.fullmatch(r'[0-9a-f]{64}', digest):
                raise ValueError(f'Invalid static image entry: {relative}')
            if sha256((SITE / relative).read_bytes()).hexdigest() != digest:
                # A revised export stays on Pages until its new bytes are uploaded and listed.
                continue
            url = f'{origin}/{digest}/{relative}'
            item[field] = url
            verified[url] = digest
            routed.add(relative)

    if not verified:
        if args.exclude_list:
            args.exclude_list.write_text('', encoding='utf-8')
        print('No matching comic images to route to Workers Static Assets.')
        return
    with ThreadPoolExecutor(max_workers=8) as pool:
        for _ in pool.map(verify_remote, verified.items()):
            pass

    payload = json.dumps(catalog, ensure_ascii=False, separators=(',', ':'))
    result = f'{CATALOGUE_HEADER}{payload};\n'
    version = sha256(result.encode('utf-8')).hexdigest()[:16]
    html = {}
    for name in ('index.html', 'comic.html', 'reader.html'):
        path = SITE / name
        updated, count = re.subn(r'catalog\.js\?v=[^"\s]+', f'catalog.js?v={version}', path.read_text(encoding='utf-8'))
        if count != 1:
            raise ValueError(f'Expected one versioned catalogue script in {name}.')
        html[path] = updated
    catalog_path.write_text(result, encoding='utf-8')
    for path, updated in html.items():
        path.write_text(updated, encoding='utf-8')
    if args.exclude_list:
        still_referenced = {item[field] for comic in catalog['comics'] for item, field in image_fields(comic)}
        retained_during_cutover = {
            path
            for comic_id in config.get('retainPagesCopies', [])
            for path in config['comics'][comic_id]
        }
        retained_during_cutover.update(config.get('retainPagesPaths', []))
        omitted = sorted(routed - still_referenced - retained_during_cutover)
        size = sum((SITE / path).stat().st_size for path in omitted)
        args.exclude_list.write_text(''.join(f'/{path}\n' for path in omitted), encoding='utf-8')
        print(f'Exclude {len(omitted)} verified images ({size:,} bytes) from the Pages artifact.')
    print(f'Verified {len(verified)} public static images and updated the Pages catalogue.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f'Static image deployment stopped: {error}') from None
