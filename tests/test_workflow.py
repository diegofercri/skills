import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location('manage', Path(__file__).resolve().parents[1] / 'manage.py')
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)

# Role scopes extracted from the two-pack, four-pack and six-pack branches of unclebob/swarm-forge,
# plus Security hardening, which this collection adds to the role that hardens in each pack.
EXPECTED_PACKS = {
    '2': {'coder': ['implement'], 'cleaner': ['clean', 'structure', 'mutation', 'security']},
    '4': {'specifier': ['specify'], 'coder': ['implement', 'acceptance'],
          'refactorer': ['clean', 'properties'], 'architect': ['structure', 'mutation', 'security']},
    '6': {'specifier': ['specify', 'qa-script'], 'coder': ['implement', 'acceptance'], 'cleaner': ['clean'],
          'architect': ['structure', 'properties'], 'hardener': ['mutation', 'security'], 'qa': ['verify']},
}
HANDLES = {'trigger': {'out'}, 'agent': {'success', 'failure', 'back'}}


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='workflow test spaces ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'source'
        for folder in ('skills', 'preferences', 'licenses'):
            shutil.copytree(m.ROOT / folder, self.root / folder)
        for file in ('NOTICE.md', 'sources.json', 'catalog.json'):
            shutil.copy2(m.ROOT / file, self.root / file)

    def plan(self, pack='6', ui=False, route=None):
        document, missing = m.plan_workflow(pack, ui, route, self.root)
        return document, missing

    def nodes(self, document):
        return {node['id']: node for node in document['graph']['nodes']}

    def edges(self, document, handle):
        return [(e['source'], e['target']) for e in document['graph']['edges'] if e['sourceHandle'] == handle]

    def task(self, document, node_id):
        return self.nodes(document)[node_id]['data']['task']

    def skills(self, document, node_id):
        line = next(line for line in self.task(document, node_id).splitlines() if line.startswith('Skills: '))
        return line[len('Skills: '):line.index('. Load no others.')].replace(' and ', ', ').split(', ')

    def edit_catalog(self, change):
        path = self.root / 'catalog.json'
        catalog = json.loads(path.read_text(encoding='utf-8'))
        change(catalog)
        path.write_text(json.dumps(catalog), encoding='utf-8')

    def test_packs_keep_the_swarm_forge_role_scopes(self):
        catalog = m.validate(self.root)
        scopes = {pack: {role['name']: role['activities'] for role in spec['roles']}
                  for pack, spec in catalog['packs'].items()}
        self.assertEqual(scopes, EXPECTED_PACKS)
        for pack, roles in EXPECTED_PACKS.items():
            self.assertEqual([r['name'] for r in catalog['packs'][pack]['roles']], list(roles))

    def test_each_pack_chains_its_roles_then_the_reviewer(self):
        for pack, roles in EXPECTED_PACKS.items():
            with self.subTest(pack=pack):
                document, _ = self.plan(pack)
                chain = ['ready'] + list(roles) + ['reviewer']
                self.assertEqual(self.edges(document, 'out')[0], ('ready', chain[1]))
                self.assertEqual(self.edges(document, 'success'), list(zip(chain[1:], chain[2:])))
                self.assertEqual(self.edges(document, 'failure'), [])
                self.assertEqual(document['graph']['mode'], 'steps')
                self.assertEqual((document['format'], document['version']), ('itsaplan.agent-workflow', 1))

    def test_steps_after_the_coder_send_work_back_at_most_twice(self):
        for pack, roles in EXPECTED_PACKS.items():
            with self.subTest(pack=pack):
                document, _ = self.plan(pack)
                names = list(roles)
                senders = names[names.index('coder') + 1:] + ['reviewer']
                self.assertEqual(self.edges(document, 'back'), [(name, 'coder') for name in senders])
                for node_id, node in self.nodes(document).items():
                    self.assertEqual(node['data'].get('maxReturns'), 2 if node_id in senders else None)

    def test_triggers_find_their_columns_by_name(self):
        document, _ = self.plan('4')
        nodes = self.nodes(document)
        names = document['names']['column']
        self.assertEqual(names[str(nodes['ready']['data']['columnId'])], 'Lista para desarrollo')
        self.assertEqual(names[str(nodes['accepted']['data']['columnId'])], 'Aceptada')
        self.assertEqual(nodes['ready']['data']['trigger'], 'status')
        self.assertEqual(nodes['ready']['data']['options'], {'maxConcurrentRuns': 1})
        self.assertEqual(nodes['accepted']['data']['trigger'], 'status')
        self.assertIn(('accepted', 'integrate'), self.edges(document, 'out'))
        self.assertNotIn('agentId', json.dumps(document))

    def test_phase_tasks_point_to_the_pipeline_skill(self):
        document, _ = self.plan('6')
        coder = self.task(document, 'coder')
        self.assertIn('You run after the specifier and before the cleaner.', coder)
        self.assertIn("`references/activities/implement.md`", coder)
        self.assertIn('- Clean, owned by the cleaner.', coder)
        self.assertIn('Later steps may send the work back to you', coder)
        self.assertNotIn("Start before", coder)
        specifier = self.task(document, 'specifier')
        self.assertIn("do the pipeline skill's Start before your phases", specifier)
        self.assertNotIn('goes back to the coder', specifier)
        qa = self.task(document, 'qa')
        self.assertIn('You run last, after the hardener.', qa)
        self.assertIn("finish with the pipeline skill's Pull request", qa)
        self.assertIn('goes back to the coder', qa)
        self.assertIn("do its Review", self.task(document, 'reviewer'))
        self.assertIn('do its Integrate', self.task(document, 'integrate'))
        for node in self.nodes(document).values():
            if node['type'] == 'agent':
                self.assertIn('Load the pipeline skill', node['data']['task'])
                self.assertNotIn('\u2014', node['data']['task'])

    def test_each_step_loads_its_phase_skills(self):
        document, _ = self.plan('6')
        self.assertEqual(self.skills(document, 'cleaner'), ['the pipeline skill', 'code-quality', 'refactoring', 'testing'])
        self.assertEqual(self.skills(document, 'architect'), ['the pipeline skill', 'architecture', 'refactoring', 'testing'])
        self.assertEqual(self.skills(document, 'reviewer'), ['the pipeline skill', 'review', 'security', 'code-quality', 'architecture'])
        self.assertEqual(self.skills(document, 'integrate'), ['the pipeline skill'])

    def test_ui_skill_needs_the_ui_option_and_a_phase_with_a_ui(self):
        document, _ = self.plan('6')
        self.assertNotIn('ui-quality', json.dumps(document))
        document, _ = self.plan('6', ui=True)
        for node_id in ('specifier', 'coder', 'qa', 'reviewer'):
            self.assertIn('ui-quality', self.skills(document, node_id))
        for node_id in ('cleaner', 'architect', 'hardener', 'integrate'):
            self.assertNotIn('ui-quality', self.skills(document, node_id))

    def test_planned_skills_are_left_out_and_reported(self):
        def declare(catalog):
            catalog['planned']['example'] = {'layer': 'criteria'}
            catalog['activities']['mutation']['skills'].append('example')
        self.edit_catalog(declare)
        document, missing = self.plan('6')
        self.assertEqual(missing, ['example'])
        self.assertNotIn('example', self.skills(document, 'hardener'))
        self.assertIn('Not in the catalog yet: example.', self.task(document, 'hardener'))
        self.assertNotIn('Not in the catalog yet', self.task(document, 'coder'))

    def test_routes_keep_the_pack_order(self):
        document, _ = self.plan('6', route='component')
        self.assertEqual(self.edges(document, 'success'),
                         [('specifier', 'coder'), ('coder', 'cleaner'), ('cleaner', 'architect'),
                          ('architect', 'hardener'), ('hardener', 'reviewer')])
        self.assertIn("finish with the pipeline skill's Pull request", self.task(document, 'hardener'))
        self.assertIn('ruta component', document['name'])
        document, _ = self.plan('6', route='review')
        self.assertEqual(self.edges(document, 'back'), [])
        self.assertIn('No step of this workflow builds behavior', self.task(document, 'qa'))
        self.assertIn('No step of this workflow builds behavior', self.task(document, 'reviewer'))
        with self.assertRaisesRegex(m.Conflict, 'Unknown route'):
            self.plan('6', route='express')
        with self.assertRaisesRegex(m.Conflict, 'it has none'):
            self.plan('2', route='utility')
        with self.assertRaisesRegex(m.Conflict, 'Unknown pack'):
            self.plan('8')

    def test_graph_stays_within_the_limits_of_its_a_plan(self):
        for pack in EXPECTED_PACKS:
            document, _ = self.plan(pack, ui=True)
            graph = document['graph']
            ids = [node['id'] for node in graph['nodes']]
            self.assertLessEqual(len(ids), 50)
            self.assertLessEqual(len(graph['edges']), 100)
            self.assertEqual(len(set(ids)), len(ids))
            types = {node['id']: node['type'] for node in graph['nodes']}
            for node in graph['nodes']:
                self.assertRegex(node['id'], r'^[A-Za-z0-9_-]{1,64}$')
                if node['type'] == 'agent':
                    self.assertLessEqual(len(node['data']['task']), 20000)
            for item in graph['edges']:
                self.assertIn(item['sourceHandle'], HANDLES[types[item['source']]])
                self.assertEqual(types[item['target']], 'agent')
            self.assertLessEqual(len(document['name']), 120)
            self.assertLessEqual(len(document['description']), 2000)
            self.assertLessEqual(len(graph['notes'][0]['data']['text']), 5000)

    def test_limits_are_enforced(self):
        document, _ = self.plan('2')
        self.nodes(document)['coder']['data']['task'] = 'x' * 20001
        with self.assertRaisesRegex(m.Conflict, 'task of coder is too long'):
            m.check_workflow(document)

    def test_output_is_deterministic(self):
        self.assertEqual(json.dumps(self.plan('6', ui=True)), json.dumps(self.plan('6', ui=True)))

    def test_catalog_errors_are_reported(self):
        cases = [
            (lambda c: c['activities']['clean']['skills'].append('unknown'), 'undeclared skill unknown'),
            (lambda c: c['routes']['6'].update(utility=['cleaner', 'coder']), 'route utility'),
            (lambda c: c['packs']['2']['roles'][0]['activities'].append('clean'), 'two roles'),
            (lambda c: c['activities'].pop('verify'), 'no activity'),
            (lambda c: c['planned'].update({'testing': {'layer': 'criteria'}}), 'both built and planned'),
            (lambda c: c['packs']['2']['roles'][0].update(name='integrate'), 'taken by a workflow node'),
            (lambda c: c['workflow']['columns'].update(accepted='Lista para desarrollo'), 'two distinct column names'),
            (lambda c: c['workflow'].update(returns=11), 'returns must be'),
            (lambda c: c['workflow'].update(concurrent_runs=True), 'concurrent_runs must be'),
        ]
        original = (self.root / 'catalog.json').read_text(encoding='utf-8')
        for change, message in cases:
            with self.subTest(message=message):
                (self.root / 'catalog.json').write_text(original, encoding='utf-8')
                self.edit_catalog(change)
                with self.assertRaisesRegex(m.Conflict, message):
                    m.validate(self.root)

    def test_missing_activity_file_and_em_dash_are_reported(self):
        activity = self.root / m.ACTIVITIES / 'verify.md'
        activity.unlink()
        with self.assertRaisesRegex(m.Conflict, f'Missing {m.ACTIVITIES}/verify.md'):
            m.validate(self.root)
        shutil.copy2(m.ROOT / m.ACTIVITIES / 'verify.md', activity)
        skill = self.root / 'skills/pipeline/SKILL.md'
        skill.write_text(skill.read_text(encoding='utf-8') + '\nA rule \u2014 with a dash.\n', encoding='utf-8')
        with self.assertRaisesRegex(m.Conflict, 'em dash'):
            m.validate(self.root)

    def test_cli_prints_the_import_file_and_rejects_other_options(self):
        output, errors = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            self.assertEqual(m.main(['workflow', '--pack', '2']), 0)
        self.assertEqual(json.loads(output.getvalue())['format'], 'itsaplan.agent-workflow')
        self.assertTrue(output.getvalue().isascii())
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(m.main(['workflow', '--pack', '2', '--client', 'claude']), 1)
            self.assertEqual(m.main(['workflow', '--pack', '9']), 1)
            self.assertEqual(m.main(['validate', '--pack', '2']), 1)
            self.assertEqual(m.main(['validate', '--ui']), 1)
            with self.assertRaises(SystemExit):
                m.main(['workflow'])


if __name__ == '__main__':
    unittest.main()
