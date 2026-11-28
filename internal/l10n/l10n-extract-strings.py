#!/usr/bin/env python3
"""Extract unique display strings, retaining IDs and source revisions."""
import argparse
from pathlib import Path
from common import ROOT, read, write, revision, occurrences, excluded, sources


def extract(root):
    folder = root / 'internal/l10n/labels'
    path = folder / 'en.json'
    old = read(path) if path.exists() else {'messages': {}}
    names = read(root / 'internal/l10n/exclusions.json')['labels']
    previous = old['messages']
    by_text = {m['source']: key for key, m in previous.items()}
    by_location = {o['file'] + ':' + o['identity']: key for key, m in previous.items() for o in m['occurrences']}
    groups = {}
    for file, document in sources(root):
        for _, _, pointer, identity, text in occurrences(document):
            if not excluded(text, names):
                groups.setdefault(text, []).append({'file': file.name, 'pointer': pointer, 'identity': identity})
    messages, used, changes = {}, set(), []
    # Reserve exact-text matches first; an edited shared label must not steal their ID.
    reserved = {by_text[t] for t in groups if t in by_text}
    for text, locations in sorted(groups.items()):
        key = by_text.get(text)
        if key is None:
            candidates = {by_location[o['file'] + ':' + o['identity']] for o in locations if o['file'] + ':' + o['identity'] in by_location} - reserved - used
            key = next(iter(candidates)) if len(candidates) == 1 else 'label-' + revision(text)[:16]
        used.add(key)
        message = {'source': text, 'revision': revision(text), 'occurrences': locations}
        messages[key] = message
        if key not in previous or previous[key]['source'] != text:
            change = {'id': key, 'status': 'changed' if key in previous else 'new', 'source': text, 'occurrences': locations}
            if key in previous:
                change['previous'] = previous[key]['source']
            changes.append(change)
    removed = sorted(set(previous) - used)
    write(path, {'version': 1, 'messages': messages})
    report = {'changes': changes, 'removed': removed, 'pending': {}}
    for language in ('de', 'fr', 'es'):
        target = folder / (language + '.json')
        if not target.exists():
            write(target, {'version': 1, 'messages': {}})
        translations = read(target)['messages']
        report['pending'][language] = [key for key, m in messages.items() if key not in translations or translations[key].get('source_revision') != m['revision'] or not translations[key].get('translation')]
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    import json
    print(json.dumps(extract(args.root.resolve()), ensure_ascii=False, indent=2))
