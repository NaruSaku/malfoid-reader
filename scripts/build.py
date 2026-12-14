#!/usr/bin/env python3
"""Manually export an explicit selection of approved English comic pages."""
import argparse
import hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

from PIL import Image, ImageOps
from r2_media import EXPORT, chapter_images, is_pages_chapter, public_url, settings

REPO = Path(__file__).resolve().parent.parent


def chapter_inserts(comic, item, source_root, prefix, site, quality):
    """Prepare explicitly selected bonus artwork outside numbered-page statistics."""
    inserts, jobs = [], []
    numbered = set(item.get('pageNumbers', range(1, item['lastPage'] + 1)))
    if item.get('cover'):
        numbered.add(0)
    ids, comment_pages = set(), set(numbered)
    for entry in comic.get('chapterInserts', {}).get(item['id'], []):
        identity = entry['id']
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', identity) or identity in ids:
            raise ValueError('An insert needs a unique stable ID.')
        after = entry['afterPage']
        comment_page = entry['commentPage']
        if type(after) is not int or after not in numbered:
            raise ValueError('An insert must follow an existing numbered page.')
        if type(comment_page) is not int or not 0 <= comment_page <= 1000 or comment_page in comment_pages:
            raise ValueError('An insert needs a separate unused comment key.')
        source = (source_root / entry['source']).resolve()
        if not source.is_relative_to(source_root) or not source.is_file():
            raise ValueError('Insert artwork must be inside the selected project.')
        if hashlib.sha256(source.read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError('Insert artwork differs from the selected version.')
        with Image.open(source) as image:
            width, height = ImageOps.exif_transpose(image).size
        revision = entry.get('revision', '')
        if revision and not re.fullmatch(r'[0-9a-f]{8}', revision):
            raise ValueError('An insert revision must be eight lowercase hexadecimal characters.')
        suffix = f'-{revision}' if revision else ''
        relative = (prefix / f'insert-{identity}{suffix}.webp').as_posix()
        target = site / relative
        stat = source.stat()
        jobs.append((source, target, f'{source}:{stat.st_size}:{stat.st_mtime_ns}:{quality}:insert-v1', False))
        inserts.append(dict(id=identity, afterPage=after, commentPage=comment_page, src=relative,
                            label=entry['label'], width=width, height=height))
        ids.add(identity)
        comment_pages.add(comment_page)
    return inserts, jobs


def page_posts(chapter):
    """Resolve curated ranges; explicitly pending URLs stay absent until supplied."""
    first = 0 if chapter.get('cover') else 1
    expected = set(chapter.get('pageNumbers', range(1, chapter['lastPage'] + 1)))
    if first == 0:
        expected.add(0)
    result = {}
    for post in chapter['posts']:
        if post.get('pending') is True:
            if post.get('url') is not None:
                raise ValueError('A pending original post must have a null URL.')
        elif not isinstance(post.get('url'), str) or not re.fullmatch(r'https://x\.com/wanruochenhun/status/[0-9]+', post['url']):
            raise ValueError(f'Invalid original artwork post: {post.get("url")}')
        if not re.fullmatch(r'[IVXLCDM]+', post['part']):
            raise ValueError('A post part must be a Roman numeral.')
        numbers = set(range(post['firstPage'], post['lastPage'] + 1))
        if not numbers or not numbers <= expected or numbers & result.keys():
            raise ValueError(f'Overlapping or invalid original-post range: {chapter["id"]}')
        result.update({number: post for number in numbers})
    if result.keys() != expected:
        raise ValueError(f'Every published page needs a confirmed or explicitly pending post range: {chapter["id"]}')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--library-root', type=Path, default=REPO.parent.parent,
                        help='Folder containing the separate novel/comic projects')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    library_root = args.library_root.resolve()
    config = json.loads((REPO / 'catalog.source.json').read_text())
    pages_chapters, public_base = settings()
    cache_path = REPO / '.build-cache.json'
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    site = REPO / 'site'
    jobs, comics, expected = [], [], set()
    remote_chapters = []
    insert_targets = set()
    quality = config['quality']
    if not 85 <= quality <= 100:
        raise ValueError('Use a WebP quality between 85 and 100 for readable comic text.')

    for comic in config['comics']:
        source_root = (library_root / comic['sourceRoot']).resolve()
        if not source_root.is_relative_to(library_root):
            raise ValueError('A project must be inside the library root.')
        chapters = []
        for item in comic['chapters']:
            on_pages = is_pages_chapter(pages_chapters, comic['id'], item['id'])
            if not on_pages and not public_base:
                raise ValueError('Set publicBaseUrl in r2-media.json before exporting a new chapter.')
            output = site if on_pages else EXPORT
            directory = (source_root / item['source']).resolve()
            if not directory.is_relative_to(source_root) or any(
                name in directory.parts for name in ('待确认', '历史版本', '中文版')
            ):
                raise ValueError(f'Not an approved English source directory: {directory}')
            if item['lastPage'] < 1:
                raise ValueError('A chapter must contain at least one approved page.')
            posts = page_posts(item)
            prefix = Path('comics') / comic['assetPrefix'] / item['id']
            cover_revision = item.get('coverRevision', '')
            if cover_revision and not re.fullmatch(r'[0-9a-f]{8}', cover_revision):
                raise ValueError('A cover revision must be eight lowercase hexadecimal characters.')
            cover_suffix = f'-{cover_revision}' if cover_revision else ''
            pages, entries = [], []
            if item.get('cover'):
                entries.append((0, item['cover']))
            for number in item.get('pageNumbers', range(1, item['lastPage'] + 1)):
                name = item.get('pageSources', {}).get(str(number)) or item['filenamePattern'].format(page=number)
                entries.append((number, name))
            first_source = None
            for number, name in entries:
                source = (directory / name).resolve()
                # Publication approval can include selected finished pages still awaiting formal production filing.
                publication_approved = number in item.get('publicationApprovedPages', [])
                if not source.is_relative_to(source_root) or any(
                    part in source.parts for part in ('历史版本', '中文版')
                ) or ('待确认' in source.parts and not publication_approved):
                    raise ValueError(f'Not an approved English page: {source}')
                if not source.is_file():
                    raise FileNotFoundError(f'Approved page is missing: {source}')
                first_source = first_source or source
                page_revision = item.get('pageRevisions', {}).get(str(number), '')
                if page_revision and not re.fullmatch(r'[0-9a-f]{8}', page_revision):
                    raise ValueError('A page revision must be eight lowercase hexadecimal characters.')
                page_suffix = f'-{page_revision}' if page_revision else ''
                asset_name = item.get('pageAssetNames', {}).get(str(number))
                if asset_name is not None and not re.fullmatch(r'[0-9]{3}(?:-[0-9a-f]{8})?\.webp', asset_name):
                    raise ValueError(f'Invalid page asset name: {asset_name}')
                default_name = f'cover{cover_suffix}.webp' if number == 0 else f'{number:03d}{page_suffix}.webp'
                relative = (prefix / (asset_name or default_name)).as_posix()
                target = output / relative
                if target in expected:
                    raise ValueError(f'Duplicate page asset path: {relative}')
                expected.add(target)
                stat = source.stat()
                signature = f'{source}:{stat.st_size}:{stat.st_mtime_ns}:{quality}:v1'
                jobs.append((source, target, signature, False))
                pages.append({
                    'src': relative, 'label': item.get('pageLabels', {}).get(str(number), 'Cover' if number == 0 else f'Page {number}'), 'number': number,
                    **({'displayNumber': item['pageDisplayNumbers'][str(number)]} if str(number) in item.get('pageDisplayNumbers', {}) else {}),
                    **({'commentNumber': item['pageCommentNumbers'][str(number)]} if str(number) in item.get('pageCommentNumbers', {}) else {}),
                    'originalPost': posts[number]['url'], 'postPart': posts[number]['part'],
                    **({'sourceUrl': item['storyUrl']} if comic.get('kind') == 'anthology' else {})
                })
            thumb = (prefix / f'thumbnail{cover_suffix}.webp').as_posix()
            target = output / thumb
            expected.add(target)
            stat = first_source.stat()
            jobs.append((first_source, target, f'{first_source}:{stat.st_size}:{stat.st_mtime_ns}:thumb:v1', True))
            inserts, insert_jobs = chapter_inserts(comic, item, source_root, prefix, output, quality)
            jobs.extend(insert_jobs)
            for _, target, _, _ in insert_jobs:
                expected.add(target)
                insert_targets.add(target)
            chapter = {key: item[key] for key in ('id', 'number', 'title', 'description', 'storyUrl')} | {
                'pages': pages, 'pageCount': len(pages) - bool(item.get('cover')), 'thumbnail': thumb, 'hasCover': bool(item.get('cover')),
                **({'inserts': inserts} if inserts else {}),
                **{key: item[key] for key in ('inProgress', 'publicationNote', 'sourceNote', 'pageInsertionAfter') if key in item}
            }
            chapters.append(chapter)
            if not on_pages:
                remote_chapters.append(chapter)
        public_comic = {key: value for key, value in comic.items()
                        if key not in ('sourceRoot', 'assetPrefix', 'chapters', 'chapterInserts')}
        public_comic['chapters'] = chapters
        public_comic['totalPages'] = sum(ch['pageCount'] for ch in chapters)
        public_comic['totalImages'] = sum(len(ch['pages']) for ch in chapters)
        public_comic['throughChapter'] = chapters[-1]['number']
        comics.append(public_comic)

    def convert(job):
        source, target, signature, thumbnail = job
        key = str(target.relative_to(REPO))
        if cache.get(key) == signature and target.exists():
            return key, signature, False
        target.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(source) as original:
            original.load()
            image = ImageOps.exif_transpose(original).convert('RGB')
            if not thumbnail and target not in insert_targets and image.size != (1024, 1536):
                if source.is_relative_to(library_root / '视频漫画_彩色英文无水印'):
                    pass  # Preserve the original screenshot page proportions.
                elif image.width == 1024 and image.height > 1536:
                    pass  # Preserve approved extended pages without cropping or vertical compression.
                elif image.width >= 1024 and image.height >= 1536 and image.width * 3 == image.height * 2:
                    image = image.resize((1024, 1536), Image.Resampling.LANCZOS)
                else:
                    raise ValueError(f'Unexpected comic dimensions {image.size}: {source}')
            if thumbnail:
                image.thumbnail((480, 720), Image.Resampling.LANCZOS)
            temporary = target.with_suffix('.tmp')
            image.save(temporary, format='WEBP', quality=86 if thumbnail else quality, method=6)
            temporary.replace(target)
        return key, signature, True

    changed = 0
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for index, future in enumerate(as_completed(pool.submit(convert, job) for job in jobs), 1):
            key, signature, converted = future.result()
            cache[key] = signature
            changed += converted
            if index % 20 == 0 or index == len(jobs):
                print(f'Prepared {index}/{len(jobs)} images', flush=True)

    # Keep previously published Pages files for readers who saved direct URLs.
    for path in EXPORT.rglob('*.webp'):
        if path not in expected:
            path.unlink()
    for chapter in remote_chapters:
        for image, field in chapter_images(chapter):
            relative = image[field]
            image[field] = public_url(public_base, relative, (EXPORT / relative).read_bytes())
    for comic in comics:
        first = comic['chapters'][0]
        comic['thumbnail'] = first['thumbnail']
        comic['preview'] = first['pages'][0]['src']
    public = {key: config[key] for key in ('title', 'artist')}
    public['comics'] = comics
    public['totalPages'] = sum(comic['totalPages'] for comic in comics)
    public['totalImages'] = sum(comic['totalImages'] for comic in comics)
    public['updated'] = datetime.now(timezone.utc).date().isoformat()
    payload = json.dumps(public, ensure_ascii=False, separators=(',', ':'))
    (site / 'catalog.js').write_text('window.MALFOID = ' + payload + ';\n')
    (site / '.nojekyll').touch()
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2))
    size = sum(p.stat().st_size for p in expected)
    print(f'{len(comics)} comics · {public["totalPages"]} comic pages · {public["totalImages"]} reading images · {size / 1048576:.1f} MiB exported · {changed} converted')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError) as error:
        print(f'Build stopped: {error}', file=sys.stderr)
        sys.exit(1)
