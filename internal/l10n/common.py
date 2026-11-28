"""Grafana V2 localization rules shared by extraction and generation."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANGUAGES = ('de', 'fr', 'es')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    if not path.exists() or path.read_text(encoding='utf-8') != content:
        temporary = path.with_suffix(path.suffix + '.tmp')
        temporary.write_text(content, encoding='utf-8')
        temporary.replace(path)


def revision(text):
    return hashlib.sha256(text.encode()).hexdigest()


def protected(text):
    # Placeholders and literal technical examples embedded in prose.
    pattern = r'\$\{[^}]+\}|\$[A-Za-z_][\w]*|\{\{[^}]+\}\}|https?://[^\s]+|/\^[^\n]*?\$/|\^[^\s]+\$'
    return sorted(re.findall(pattern, text))


def occurrences(document):
    """Yield parent, key, pointer, semantic identity, text; never query wiring."""
    def walk(node, path='', identity=''):
        if isinstance(node, dict):
            kind = node.get('kind', '')
            if kind == 'Panel':
                identity = 'panel:' + str(node['spec']['id'])
            elif kind.endswith('Variable'):
                identity = 'variable:' + node['spec'].get('name', '')
            for key, value in node.items():
                pointer = path + '/' + str(key).replace('~', '~0').replace('/', '~1')
                safe = False
                if isinstance(value, str) and value.strip():
                    # Whitelist contextual locations, rather than generic key names.
                    safe = (
                        key in ('title', 'description') and
                        (path == '/spec' or re.fullmatch(r'/spec/elements/[^/]+/spec', path) is not None)
                        or key == 'title' and ('/layout/' in path or '/links/' in path)
                        or key in ('label', 'description') and re.fullmatch(r'/spec/variables/\d+/spec', path) is not None
                        or key in ('displayName', 'noValue') and '/fieldConfig/defaults' in path
                        or key == 'value' and node.get('id') in ('displayName', 'noValue', 'custom.axisLabel')
                        or key == 'text' and '/mappings/' in path
                        or key in ('content', 'emptyMessage') and '/vizConfig/spec/options' in path
                        or key == 'title' and '/annotations/' in path
                        or key == 'title' and 'url' in node and '/fieldConfig/' in path
                    )
                    if safe:
                        # Override identities survive property/override reordering.
                        semantic = identity + ':' + pointer
                        match = re.search(r'/overrides/(\d+)/properties/\d+/value$', pointer)
                        if match:
                            panel = document['spec']['elements'][path.split('/')[3]]['spec']
                            override = panel['vizConfig']['spec']['fieldConfig']['overrides'][int(match[1])]
                            semantic = identity + ':override:' + json.dumps(override['matcher'], sort_keys=True) + ':' + node['id']
                        yield node, key, pointer, semantic, value
                yield from walk(value, pointer, identity)
        elif isinstance(node, list):
            for index, value in enumerate(node):
                yield from walk(value, path + '/' + str(index), identity)
    yield from walk(document)


def excluded(text, names):
    return any(text == name or text == name + ' Ø' for name in names)


def sources(root):
    paths = sorted((root / 'dashboards/en').glob('*.json'))
    if not paths:
        raise ValueError('No English dashboards found')
    return [(p, read(p)) for p in paths]
