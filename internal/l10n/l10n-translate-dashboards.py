#!/usr/bin/env python3
"""Validate catalogues and generate localized Grafana dashboards without AI."""
import argparse
import copy
import re
from urllib.parse import unquote, quote
from pathlib import Path
from common import ROOT, LANGUAGES, read, write, revision, protected, occurrences, excluded, sources


def generate(root, languages=LANGUAGES, check=False):
    folder = root / 'internal/l10n/labels'
    messages = read(folder / 'en.json')['messages']
    names = read(root / 'internal/l10n/exclusions.json')['labels']
    by_text = {m['source']: (key, m) for key, m in messages.items()}
    originals = sources(root)
    uids = {d['metadata']['name'] for _, d in originals}
    tabs = {}
    for _, d in originals:
        titles = [t['spec']['title'] for t in d['spec']['layout'].get('spec', {}).get('tabs', [])] if 'layout' in d['spec'] else []
        tabs[d['metadata']['name']] = {title.casefold(): title for title in titles}
        if 'tariffs' in tabs[d['metadata']['name']]:
            tabs[d['metadata']['name']]['tarifs'] = tabs[d['metadata']['name']]['tariffs']
    outputs = []
    for language in languages:
        translations = read(folder / (language + '.json'))['messages']
        mapping = {}
        for key, message in messages.items():
            entry = translations.get(key, {})
            text = entry.get('translation')
            if entry.get('source_revision') != message['revision'] or not isinstance(text, str) or not text.strip():
                raise ValueError(f'{language}: missing/stale translation: {key}: {message["source"]}')
            if protected(text) != protected(message['source']):
                raise ValueError(f'{language}: changed placeholders: {key}')
            mapping[message['source']] = text
        for path, original in originals:
            document = copy.deepcopy(original)
            for parent, key, _, _, source in list(occurrences(document)):
                if excluded(source, names):
                    continue
                if source not in by_text or by_text[source][1]['revision'] != revision(source):
                    raise ValueError(f'Source catalogue out of date: {path.name}: {source}')
                parent[key] = mapping[source]
            document['metadata']['name'] += '-' + language
            # Dashboard dropdowns search by tags; isolate each language's menu.
            tag_map = {tag: tag + '-' + language for tag in document['spec'].get('tags', [])}
            document['spec']['tags'] = [tag_map[tag] for tag in document['spec'].get('tags', [])]
            for link in document['spec'].get('links', []):
                if link.get('type') == 'dashboards':
                    link['tags'] = [tag_map.get(tag, tag + '-' + language) for tag in link.get('tags', [])]
            def references(node):
                if isinstance(node, dict):
                    for key, value in node.items():
                        if key == 'url' and isinstance(value, str):
                            # Local Grafana navigation only; leave external URLs alone.
                            match = re.match(r'^/(?:d|d-solo)/([^/?#]+)', value)
                            target_uid = match[1] if match else None
                            node[key] = re.sub(r'^(/(?:d|d-solo)/)([^/?#]+)', lambda m: m[1] + m[2] + '-' + language if m[2] in uids else m[0], value)
                            if target_uid in tabs:
                                def translate_tab(match):
                                    title = tabs[target_uid].get(unquote(match[2]).casefold())
                                    return match[1] + quote(mapping.get(title, title), safe='') if title else match[0]
                                node[key] = re.sub(r'([?&]dtab=)([^&#]+)', translate_tab, node[key])
                        elif key == 'displayName' and isinstance(value, str) and value in mapping and 'desc' in node:
                            # Table sortBy refers to the rendered display name.
                            node[key] = mapping[value]
                        else:
                            references(value)
                elif isinstance(node, list):
                    for value in node:
                        references(value)
            references(document)
            outputs.append((root / 'dashboards' / language / path.name, document))
    # Validate every language before writing any dashboard.
    for path, document in outputs:
        if check:
            if not path.exists() or read(path) != document:
                raise ValueError(f'Generated dashboard is missing or outdated: {path}')
        else:
            write(path, document)
    return len(outputs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--languages', nargs='+', choices=LANGUAGES, default=list(LANGUAGES))
    parser.add_argument('--check', action='store_true', help='Validate catalogues and existing outputs without writing')
    args = parser.parse_args()
    try:
        count = generate(args.root.resolve(), args.languages, args.check)
        print(f'{"Validated" if args.check else "Generated"} {count} dashboards.')
    except (ValueError, KeyError) as error:
        parser.exit(1, str(error) + '\n')
