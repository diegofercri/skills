import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 has no TOML parser in the standard library.
    tomllib = None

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


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='agents test spaces ')
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.root = base / 'source'
        for folder in ('skills', 'agents', 'preferences', 'licenses'):
            shutil.copytree(m.ROOT / folder, self.root / folder)
        for file in ('NOTICE.md', 'sources.json', 'catalog.json'):
            shutil.copy2(m.ROOT / file, self.root / file)
        self.project = base / 'project with spaces'
        self.project.mkdir()
        self.home = base / 'home'
        self.home.mkdir()

    def generate(self, pack='6', clients=('claude', 'codex'), stacks=()):
        changes, missing = m.plan_agents(self.project, pack, set(clients), list(stacks), self.home, self.root)
        m.transact(self.project, changes, m.AGENT_LOCK)
        return changes, missing

    def names(self, client='claude'):
        folder, extension, _ = m.AGENT_LAYOUT[client]
        return sorted(path.stem for path in (self.project / folder).glob(f'*{extension}'))

    def text(self, role):
        return (self.project / '.claude/agents' / f'{role}.md').read_text(encoding='utf-8')

    def preloaded(self, role):
        front = self.text(role).split('---\n')[1]
        return [line[4:] for line in front.splitlines() if line.startswith('  - ')]

    def snapshot(self):
        return {p.relative_to(self.project).as_posix(): p.read_bytes() for p in self.project.rglob('*') if p.is_file()}

    def edit_catalog(self, change):
        path = self.root / 'catalog.json'
        catalog = json.loads(path.read_text(encoding='utf-8'))
        change(catalog)
        path.write_text(json.dumps(catalog), encoding='utf-8')

    def add_stack(self, name, ui, built):
        """Declare a stack the real catalog lacks, so these tests hold whichever stack skills exist."""
        if built:
            folder = self.root / 'skills' / name
            folder.mkdir()
            (folder / 'SKILL.md').write_text(f'---\nname: {name}\ndescription: Test skill {name}.\n---\n\n# {name}\n', encoding='utf-8')

        def declare(catalog):
            catalog['skills' if built else 'planned'][name] = {'layer': 'stack'}
            catalog['stacks'][name] = {'skill': name, 'ui': ui, 'detect': [f'{name}.toml']}
        self.edit_catalog(declare)

    def test_packs_keep_the_swarm_forge_role_scopes(self):
        catalog = m.validate(self.root)
        scopes = {pack: {role['name']: role['activities'] for role in spec['roles']}
                  for pack, spec in catalog['packs'].items()}
        self.assertEqual(scopes, EXPECTED_PACKS)
        for pack, roles in EXPECTED_PACKS.items():
            self.assertEqual([r['name'] for r in catalog['packs'][pack]['roles']], list(roles))

    def test_each_pack_generates_its_roles_and_the_reviewer(self):
        for pack, roles in EXPECTED_PACKS.items():
            self.generate(pack)
            expected = sorted(list(roles) + ['reviewer'])
            self.assertEqual(self.names('claude'), expected)
            self.assertEqual(self.names('codex'), expected)

    def test_markers_carry_pack_and_order(self):
        self.generate('6', clients=['claude'])
        for order, role in enumerate(EXPECTED_PACKS['6'], start=1):
            match = m.MARK_RE.search(self.text(role))
            self.assertEqual((match['pack'], match['role'], match['order']), ('6', role, str(order)))
        self.assertEqual(m.MARK_RE.search(self.text('reviewer'))['order'], '0')

    def test_claude_agents_preload_only_their_phase_skills(self):
        self.generate('6', clients=['claude'])
        self.assertEqual(self.preloaded('cleaner'), ['code-quality', 'refactoring', 'testing'])
        self.assertEqual(self.preloaded('architect'), ['architecture', 'refactoring', 'testing'])
        self.assertEqual(self.preloaded('specifier'), ['testing'])
        for role in list(EXPECTED_PACKS['6']) + ['reviewer']:
            self.assertIn('disallowedTools: Agent, Skill', self.text(role))
        self.assertIn('tools: Read, Grep, Glob, Bash', self.text('reviewer'))
        self.assertNotIn('\ntools:', self.text('coder'))

    def test_planned_skills_are_left_out_and_reported(self):
        self.add_stack('example', ui=False, built=False)
        _, missing = self.generate('6', clients=['claude'], stacks=['example'])
        self.assertEqual(missing, ['example'])
        self.assertNotIn('example', self.preloaded('coder'))
        self.assertEqual(self.preloaded('hardener'), ['testing', 'code-quality', 'security'])
        self.assertIn('Not in the catalog yet: example.', self.text('hardener'))

    def test_stack_and_ui_skills_follow_the_phase(self):
        self.add_stack('example-ui', ui=True, built=True)
        _, missing = self.generate('6', clients=['claude'], stacks=['example-ui'])
        self.assertNotIn('example-ui', missing)
        self.assertEqual(self.preloaded('coder'), ['code-quality', 'architecture', 'testing', 'ui-quality', 'example-ui'])
        self.assertEqual(self.preloaded('specifier'), ['testing', 'ui-quality'])
        self.assertEqual(self.preloaded('cleaner'), ['code-quality', 'refactoring', 'testing', 'example-ui'])
        self.assertEqual(self.preloaded('qa'), ['testing', 'ui-quality', 'example-ui'])
        self.assertEqual(self.preloaded('reviewer'), ['review', 'security', 'code-quality', 'architecture', 'ui-quality', 'example-ui'])

    def test_codex_agents_disable_the_other_catalog_skills(self):
        if tomllib is None:
            self.skipTest('tomllib needs Python 3.11+')
        self.generate('4', clients=['codex'])
        built = set(m.skill_names(self.root))
        for role, activities in list(EXPECTED_PACKS['4'].items()) + [('reviewer', ['review'])]:
            data = tomllib.loads((self.project / '.codex/agents' / f'{role}.toml').read_text(encoding='utf-8'))
            self.assertEqual(data['name'], role)
            self.assertTrue(data['description'] and data['developer_instructions'])
            self.assertEqual(data['skills']['bundled'], {'enabled': False})
            disabled = {Path(entry['path']).parent.name for entry in data['skills']['config']}
            allowed = built - disabled
            for entry in data['skills']['config']:
                self.assertEqual(Path(entry['path']), self.home / '.agents/skills' / Path(entry['path']).parent.name / 'SKILL.md')
                self.assertIs(entry['enabled'], False)
            catalog = m.load_catalog(self.root)
            expected = {s for a in activities for s in catalog['activities'][a]['skills']} & built
            self.assertEqual(allowed, expected)

    def test_prompt_states_ownership_and_inlines_the_handoff(self):
        self.generate('6', clients=['claude'])
        cleaner = self.text('cleaner')
        self.assertIn('# Common law', cleaner)
        self.assertIn('You run after the coder and hand off to the architect.', cleaner)
        self.assertIn('- Verify, owned by QA.', cleaner)
        self.assertIn('### Format', cleaner)
        self.assertNotIn('## Structure\n', cleaner)
        qa = self.text('qa')
        self.assertIn('You run last, after the hardener', qa)
        reviewer = self.text('reviewer')
        self.assertNotIn('Not yours', reviewer)
        self.assertNotIn('### Format', reviewer)

    def test_regeneration_is_idempotent(self):
        self.generate('2')
        changes, _ = m.plan_agents(self.project, '2', {'claude', 'codex'}, [], self.home, self.root)
        self.assertEqual(changes, {})

    def test_pack_switch_removes_stale_generated_agents(self):
        self.generate('6')
        self.generate('2')
        self.assertEqual(self.names('claude'), ['cleaner', 'coder', 'reviewer'])
        self.assertEqual(self.names('codex'), ['cleaner', 'coder', 'reviewer'])

    def test_hand_edit_blocks_regeneration_and_changes_nothing(self):
        self.generate('6')
        path = self.project / '.claude/agents/coder.md'
        path.write_text(path.read_text(encoding='utf-8') + '\nMy local rule\n', encoding='utf-8')
        before = self.snapshot()
        with self.assertRaisesRegex(m.Conflict, 'edited by hand'):
            self.generate('2')
        self.assertEqual(self.snapshot(), before)

    def test_agent_written_by_someone_else_is_never_overwritten(self):
        path = self.project / '.claude/agents/coder.md'
        path.parent.mkdir(parents=True)
        path.write_text('---\nname: coder\ndescription: Mine.\n---\n', encoding='utf-8')
        with self.assertRaisesRegex(m.Conflict, 'did not generate'):
            self.generate('2', clients=['claude'])
        self.assertIn('Mine.', path.read_text(encoding='utf-8'))

    def test_foreign_agents_survive_regeneration(self):
        path = self.project / '.claude/agents/mine.md'
        path.parent.mkdir(parents=True)
        path.write_text('---\nname: mine\ndescription: Mine.\n---\n', encoding='utf-8')
        self.generate('6', clients=['claude'])
        self.generate('2', clients=['claude'])
        self.assertTrue(path.is_file())

    def test_line_ending_conversion_is_not_an_edit(self):
        self.generate('2', clients=['claude'])
        path = self.project / '.claude/agents/coder.md'
        path.write_bytes(path.read_bytes().replace(b'\n', b'\r\n'))
        self.assertEqual(m.agent_status(path.read_bytes()), 'clean')
        self.generate('2', clients=['claude'])
        self.assertNotIn(b'\r\n', path.read_bytes())

    def test_detect_stacks(self):
        catalog = m.load_catalog(self.root)
        self.assertEqual(m.detect_stacks(self.project, catalog), [])
        (self.project / 'go.mod').write_text('module example.com/app\n')
        (self.project / 'web').mkdir()
        (self.project / 'web/astro.config.mjs').write_text('export default {}\n')
        (self.project / 'shared').mkdir()
        (self.project / 'shared/build.gradle.kts').write_text('plugins { kotlin("multiplatform") }\n')
        (self.project / 'iosApp/iosApp.xcodeproj').mkdir(parents=True)
        (self.project / 'supabase').mkdir()
        (self.project / 'supabase/config.toml').write_text('')
        (self.project / 'docker-compose.yml').write_text('services: {}\n')
        self.assertEqual(m.detect_stacks(self.project, catalog), ['go', 'astro', 'kmp', 'swift', 'supabase', 'compose'])

    def test_plain_gradle_project_is_not_multiplatform(self):
        (self.project / 'build.gradle.kts').write_text('plugins { kotlin("jvm") }\n')
        self.assertEqual(m.detect_stacks(self.project, m.load_catalog(self.root)), [])

    def test_multiplatform_plugin_from_the_version_catalog_is_detected(self):
        (self.project / 'shared').mkdir()
        (self.project / 'shared/build.gradle.kts').write_text('plugins { alias(libs.plugins.kotlinMultiplatform) }\n')
        self.assertEqual(m.detect_stacks(self.project, m.load_catalog(self.root)), ['kmp'])

    def test_catalog_errors_are_reported(self):
        cases = [
            (lambda c: c['activities']['clean']['skills'].append('unknown'), 'undeclared skill unknown'),
            (lambda c: c['routes']['6'].update(utility=['cleaner', 'coder']), 'route utility'),
            (lambda c: c['packs']['2']['roles'][0]['activities'].append('clean'), 'two roles'),
            (lambda c: c['activities'].pop('verify'), 'no activity'),
            (lambda c: c['planned'].update({'testing': {'layer': 'criteria'}}), 'both built and planned'),
        ]
        original = (self.root / 'catalog.json').read_text(encoding='utf-8')
        for change, message in cases:
            with self.subTest(message=message):
                (self.root / 'catalog.json').write_text(original, encoding='utf-8')
                self.edit_catalog(change)
                with self.assertRaisesRegex(m.Conflict, message):
                    m.validate(self.root)

    def test_missing_activity_file_and_em_dash_are_reported(self):
        (self.root / 'agents/activities/verify.md').unlink()
        with self.assertRaisesRegex(m.Conflict, 'Missing agents/activities/verify.md'):
            m.validate(self.root)
        shutil.copy2(m.ROOT / 'agents/activities/verify.md', self.root / 'agents/activities/verify.md')
        law = self.root / 'agents/law.md'
        law.write_text(law.read_text(encoding='utf-8') + '\nA rule \u2014 with a dash.\n', encoding='utf-8')
        with self.assertRaisesRegex(m.Conflict, 'em dash'):
            m.validate(self.root)

    def test_cli_preview_writes_nothing_and_rejects_opencode(self):
        argv = ['agents', '--pack', '2', '--project', str(self.project), '--home', str(self.home), '--stack', 'none']
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            self.assertEqual(m.main(argv + ['--client', 'claude', '--dry-run']), 0)
            self.assertEqual(self.snapshot(), {})
            self.assertEqual(m.main(argv + ['--client', 'opencode']), 1)
            self.assertEqual(m.main(['validate', '--pack', '2']), 1)
        self.assertIn('Preview: pack 2 for claude', output.getvalue())


if __name__ == '__main__':
    unittest.main()
