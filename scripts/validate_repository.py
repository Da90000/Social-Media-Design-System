"""Validate the portable reference study using the Python standard library."""
from pathlib import Path
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
import argparse
import csv
import hashlib
import json
import re


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study', default='studies/design-ref-2026-11-29')
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    study = (repo / args.study).resolve()
    if not study.is_relative_to(repo):
        raise SystemExit('Study must be inside this repository.')
    manifest = json.loads((study / 'manifest.json').read_text(encoding='utf-8'))
    observations = json.loads((study / 'image-observations.json').read_text(encoding='utf-8'))
    source_root = (study / manifest['source_root']).resolve()
    errors = []
    count = manifest['image_count']
    images = manifest['images']
    ids = [item['id'] for item in images]
    if len(images) != count or len(set(ids)) != count:
        errors.append('Manifest image count/IDs do not agree.')
    if len(observations) != count or {item['id'] for item in observations} != set(ids):
        errors.append('Per-file observations do not cover the manifest exactly.')
    for item in observations:
        if not item.get('concept', '').strip():
            errors.append(f"Missing concept note: {item['id']}")
    hashes = Counter()
    for item in images:
        path = (source_root / item['relative_path']).resolve()
        if not path.is_relative_to(repo):
            errors.append(f"Reference escapes repository: {item['id']}")
            continue
        if not path.is_file():
            errors.append(f"Missing original: {item['id']}")
            continue
        if path.stat().st_size != item['bytes']:
            errors.append(f"Original size mismatch: {item['id']}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != item['sha256']:
            errors.append(f"Original hash mismatch: {item['id']}")
        hashes[digest] += 1
    if len(hashes) != manifest['exact_unique_files']:
        errors.append('Byte-distinct original count does not match manifest.')
    folders = manifest['folders']
    if len(folders) != manifest['folder_count'] or sum(item['count'] for item in folders) != count:
        errors.append('Folder counts do not agree with the manifest.')
    for folder in folders:
        for sheet in folder['sheets']:
            if not (study / sheet).is_file():
                errors.append(f'Missing contact sheet: {sheet}')
    with (study / 'image-inventory.csv').open(encoding='utf-8-sig', newline='') as handle:
        csv_rows = list(csv.DictReader(handle))
    if len(csv_rows) != count or {row['id'] for row in csv_rows} != set(ids):
        errors.append('CSV inventory does not match manifest.')
    for path in repo.rglob('*.json'):
        if '.git' not in path.parts:
            try:
                json.loads(path.read_text(encoding='utf-8'))
            except (ValueError, UnicodeError) as exc:
                errors.append(f'Invalid JSON {path.relative_to(repo)}: {exc}')

    checked_links = 0

    def check_link(source, target):
        nonlocal checked_links
        target = target.strip().strip('<>')
        if not target or target.startswith(('#', 'http://', 'https://', 'mailto:', 'data:')):
            return
        if re.match(r'^[A-Za-z]:[\\/]', target) or target.startswith('file:'):
            errors.append(f'Nonportable link in {source.relative_to(repo)}')
            return
        target_path = unquote(urlsplit(target).path)
        if not target_path:
            return
        dest = (source.parent / target_path).resolve()
        checked_links += 1
        if not dest.is_relative_to(repo) or not dest.exists():
            errors.append(f'Broken/local escaping link in {source.relative_to(repo)}: {target}')

    class Links(HTMLParser):
        def __init__(self, source):
            super().__init__()
            self.source = source

        def handle_starttag(self, tag, attrs):
            for key, value in attrs:
                if key in {'href', 'src'} and value:
                    check_link(self.source, value)

    for source in repo.rglob('*.md'):
        if '.git' in source.parts:
            continue
        text = source.read_text(encoding='utf-8')
        for match in re.finditer(r'!?\[[^\]]+\]\((?:<([^>]+)>|([^\n)]+))\)', text):
            check_link(source, match.group(1) or match.group(2))
    html = study / 'index.html'
    if not html.is_file():
        errors.append('Gallery has not been built.')
    else:
        Links(html).feed(html.read_text(encoding='utf-8'))
    summary = {
        'originals': len(images),
        'byte_distinct_originals': len(hashes),
        'observation_notes': len(observations),
        'folders': len(folders),
        'contact_sheets': sum(len(folder['sheets']) for folder in folders),
        'local_links_checked': checked_links,
        'errors': errors,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=True))
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
