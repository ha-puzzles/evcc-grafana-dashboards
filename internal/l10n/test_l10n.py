import importlib.util
import tempfile
import unittest
from pathlib import Path
from common import read, write, occurrences


def load(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

extract = load('l10n-extract-strings.py', 'extract').extract
generate = load('l10n-translate-dashboards.py', 'generate').generate


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        write(self.root / 'internal/l10n/exclusions.json', {'labels': ['Garage', 'Stellplatz']})
        self.source = self.root / 'dashboards/en/today.json'
        self.document = {'metadata': {'name': 'today'}, 'spec': {'title': 'Today', 'links': [{'title': 'Details', 'url': '/d/today?var-x=1#section'}, {'title': 'External', 'url': 'https://example.org/d/today'}], 'elements': {'panel-1': {'kind': 'Panel', 'spec': {'id': 1, 'title': 'Power $loadpoint', 'data': {'expr': 'power_value', 'legendFormat': 'Power'}, 'vizConfig': {'spec': {'fieldConfig': {'defaults': {'displayName': 'Garage Ø'}, 'overrides': []}}}}}}}}
        write(self.source, self.document)

    def fill(self):
        catalogue = read(self.root / 'internal/l10n/labels/en.json')['messages']
        for lang in ('de', 'fr', 'es'):
            write(self.root / f'internal/l10n/labels/{lang}.json', {'messages': {k: {'source_revision': v['revision'], 'translation': 'Translated ' + v['source']} for k, v in catalogue.items()}})

    def test_incremental_and_generation(self):
        first = extract(self.root)
        self.assertTrue(first['changes'])
        self.assertEqual(extract(self.root)['changes'], [])
        self.assertTrue(extract(self.root)['pending']['de'])
        self.fill()
        self.assertEqual(extract(self.root)['pending']['de'], [])
        generate(self.root)
        generate(self.root, check=True)
        d = read(self.root / 'dashboards/de/today.json')
        self.assertEqual(d['metadata']['name'], 'today-de')
        self.assertEqual(d['spec']['links'][0]['url'], '/d/today-de?var-x=1#section')
        self.assertEqual(d['spec']['links'][1]['url'], 'https://example.org/d/today')
        panel = d['spec']['elements']['panel-1']['spec']
        self.assertEqual(panel['vizConfig']['spec']['fieldConfig']['defaults']['displayName'], 'Garage Ø')
        self.assertEqual(panel['data'], self.document['spec']['elements']['panel-1']['spec']['data'])
        self.assertEqual(read(self.source), self.document)
        self.document['spec']['elements']['panel-1']['spec']['title'] = 'Energy $loadpoint'
        write(self.source, self.document)
        report = extract(self.root)
        self.assertEqual(report['changes'][0]['status'], 'changed')
        self.assertEqual(len(report['pending']['de']), 1)
        self.assertEqual(len(extract(self.root)['pending']['de']), 1)
        with self.assertRaises(ValueError):
            generate(self.root)

    def test_missing_and_placeholders_do_not_write_outputs(self):
        extract(self.root)
        with self.assertRaises(ValueError):
            generate(self.root)
        self.fill()
        target = self.root / 'internal/l10n/labels/es.json'
        d = read(target)
        for entry in d['messages'].values():
            entry['translation'] = entry['translation'].replace('$loadpoint', '')
        write(target, d)
        with self.assertRaises(ValueError):
            generate(self.root)
        self.assertFalse((self.root / 'dashboards/de').exists())

    def test_removed_and_shared(self):
        extract(self.root)
        self.document['spec']['elements']['panel-1']['spec']['title'] = 'Today'
        write(self.source, self.document)
        result = extract(self.root)
        self.assertEqual(len(result['removed']), 1)
        catalogue = read(self.root / 'internal/l10n/labels/en.json')['messages']
        entry = next(v for v in catalogue.values() if v['source'] == 'Today')
        self.assertEqual(len(entry['occurrences']), 2)

    def test_sort_references_and_idempotence(self):
        panel = self.document['spec']['elements']['panel-1']['spec']
        panel['vizConfig']['spec']['fieldConfig']['defaults']['displayName'] = 'Power'
        panel['vizConfig']['spec']['options'] = {'sortBy': [{'displayName': 'Power', 'desc': True}]}
        write(self.source, self.document)
        extract(self.root)
        self.fill()
        generate(self.root)
        path = self.root / 'dashboards/de/today.json'
        before = path.read_bytes()
        generate(self.root)
        self.assertEqual(path.read_bytes(), before)
        p = read(path)['spec']['elements']['panel-1']['spec']
        self.assertEqual(p['vizConfig']['spec']['options']['sortBy'][0]['displayName'], 'Translated Power')
        path.write_text('{}')
        with self.assertRaises(ValueError):
            generate(self.root, check=True)

    def test_override_links_and_translated_tabs(self):
        self.document['spec']['tags'] = ['EVCC']
        self.document['spec']['links'].append({'type': 'dashboards', 'title': 'Dashboards', 'tags': ['EVCC']})
        self.document['spec']['layout'] = {'spec': {'tabs': [{'spec': {'title': 'Grid'}}, {'spec': {'title': 'Tariffs'}}]}}
        panel = self.document['spec']['elements']['panel-1']['spec']
        panel['vizConfig']['spec']['fieldConfig']['overrides'] = [{'matcher': {'id': 'byName', 'options': 'gridPower'}, 'properties': [{'id': 'links', 'value': [{'title': 'More details: Grid', 'url': '/d/today?from=now&dtab=grid#x'}, {'title': 'Tariffs', 'url': '/d/today?dtab=tarifs'}]}]}]
        write(self.source, self.document)
        extract(self.root)
        self.fill()
        generate(self.root)
        d = read(self.root / 'dashboards/de/today.json')
        links = d['spec']['elements']['panel-1']['spec']['vizConfig']['spec']['fieldConfig']['overrides'][0]['properties'][0]['value']
        self.assertEqual(d['spec']['tags'], ['EVCC-de'])
        self.assertEqual(d['spec']['links'][-1]['tags'], ['EVCC-de'])
        self.assertEqual(links[0]['title'], 'Translated More details: Grid')
        self.assertEqual(links[0]['url'], '/d/today-de?from=now&dtab=Translated%20Grid#x')
        self.assertEqual(links[1]['url'], '/d/today-de?dtab=Translated%20Tariffs')
