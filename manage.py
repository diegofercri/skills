#!/usr/bin/env python3
"""Install the personal collection. Python 3.10+, standard library only."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
CATALOG = 'catalog.json'
CLIENTS = ('claude', 'codex', 'opencode')
ACTIVITIES = 'skills/pipeline/references/activities'
WORKFLOW_FORMAT = 'itsaplan.agent-workflow'
WORKFLOW_LIMITS = {'nodes': 50, 'edges': 100, 'task': 20000, 'note': 5000, 'name': 120, 'description': 2000}
WORKFLOW_NODES = ('ready', 'accepted', 'integrate')
NODE_ID = re.compile(r'[A-Za-z0-9_-]{1,64}')
SLUG = re.compile(r'[a-z][a-z0-9-]*')
LEGACY = ('clean-architecture', 'clean-code', 'code-review-mastery',
          'refactoring-patterns', 'test-strategy', 'antislop', 'antislop-code',
          'antislop-ui', 'antislop-human', 'antislop-copywriting', 'security-audit',
          'kent-beck-style', 'thermos', 'thermo-nuclear-review',
          'thermo-nuclear-code-quality-review')
START = b'<!-- personal-dev-skills:start -->'
END = b'<!-- personal-dev-skills:end -->'


class Conflict(Exception):
    pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return path.read_bytes() if path.exists() else None


def safe_path(home, relative):
    """Reject traversal and symlinks/junctions before accessing managed files."""
    rel = Path(relative)
    if rel.is_absolute() or '..' in rel.parts or not rel.parts:
        raise Conflict(f'Invalid manifest path: {relative}')
    path = home / rel
    current = path
    while current != home:
        if current.is_symlink() or (hasattr(current, 'is_junction') and current.is_junction()):
            raise Conflict(f'Linked destination: {current}')
        # Python 3.10/3.11 on Windows: junctions are reparse points too.
        if os.name == 'nt' and current.exists():
            if getattr(current.stat(follow_symlinks=False), 'st_file_attributes', 0) & 1024:
                raise Conflict(f'Reparse destination: {current}')
        current = current.parent
    if not path.resolve().is_relative_to(home):
        raise Conflict(f'Destination escapes home: {path}')
    return path


def layout(client):
    return {
        'claude': ('.claude/skills', '.claude/CLAUDE.md'),
        'codex': ('.agents/skills', '.codex/AGENTS.md'),
        'opencode': ('.config/opencode/skills', '.config/opencode/AGENTS.md'),
    }[client]


def load_catalog(root=ROOT):
    try:
        catalog = json.loads((root / CATALOG).read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise Conflict(f'Unreadable {CATALOG}: {error}') from None
    if not isinstance(catalog, dict) or catalog.get('version') != 1:
        raise Conflict(f'Unsupported {CATALOG} version')
    return catalog


def skill_names(root=ROOT):
    """Skills that exist in skills/ and are installed together."""
    return tuple(sorted(load_catalog(root).get('skills', {})))


def managed_names(root=ROOT):
    """Skill folders an install manifest may own: built, planned or retired."""
    catalog = load_catalog(root)
    return set(catalog.get('skills', {})) | set(catalog.get('planned', {})) | set(catalog.get('retired', []))


def catalog_errors(root, catalog):
    errors = []
    skills, planned = catalog.get('skills', {}), catalog.get('planned', {})
    known = set(skills) | set(planned)
    if set(skills) & set(planned):
        errors.append(f'{CATALOG}: a skill cannot be both built and planned')
    if set(catalog.get('retired', [])) & known:
        errors.append(f'{CATALOG}: a retired skill is still declared')
    if catalog.get('ui_skill') not in known:
        errors.append(f'{CATALOG}: ui_skill must be a declared skill')
    activities = catalog.get('activities', {})
    for name, activity in activities.items():
        if not SLUG.fullmatch(name):
            errors.append(f'{CATALOG}: invalid activity name {name}')
        for key in ('title', 'summary'):
            if not activity.get(key) or re.search(r'[:#\n]', activity[key]):
                errors.append(f'{CATALOG}: activity {name} needs a plain {key}')
        for skill in activity.get('skills', []):
            if skill not in known:
                errors.append(f'{CATALOG}: activity {name} uses undeclared skill {skill}')
        if not (root / ACTIVITIES / f'{name}.md').is_file():
            errors.append(f'Missing {ACTIVITIES}/{name}.md')
    folder = root / ACTIVITIES
    for orphan in sorted({p.stem for p in folder.glob('*.md')} - set(activities)) if folder.is_dir() else ():
        errors.append(f'{ACTIVITIES}/{orphan}.md has no activity in {CATALOG}')
    packs, used = catalog.get('packs', {}), set()
    reviewer = catalog.get('reviewer', {})
    for pack, spec in packs.items():
        roles = spec.get('roles', [])
        names = [role.get('name', '') for role in roles]
        owned = [activity for role in roles for activity in role.get('activities', [])]
        if not roles or len(set(names)) != len(names) or reviewer.get('name') in names:
            errors.append(f'{CATALOG}: pack {pack} needs unique role names, distinct from the reviewer')
        if len(owned) != len(set(owned)):
            errors.append(f'{CATALOG}: pack {pack} assigns an activity to two roles')
        for role in roles:
            if not SLUG.fullmatch(role.get('name', '')) or not role.get('activities'):
                errors.append(f'{CATALOG}: pack {pack} has an invalid role {role}')
        for route, members in catalog.get('routes', {}).get(pack, {}).items():
            if [name for name in names if name in members] != members:
                errors.append(f'{CATALOG}: route {route} must follow the order of pack {pack}')
        used.update(owned)
    for pack in set(catalog.get('routes', {})) - set(packs):
        errors.append(f'{CATALOG}: routes for unknown pack {pack}')
    if not SLUG.fullmatch(reviewer.get('name', '')) or not reviewer.get('activities'):
        errors.append(f'{CATALOG}: invalid reviewer')
    used.update(reviewer.get('activities', []))
    for activity in sorted(used - set(activities)):
        errors.append(f'{CATALOG}: unknown activity {activity}')
    for activity in sorted(set(activities) - used):
        errors.append(f'{CATALOG}: activity {activity} has no role')
    roles = {role.get('name') for spec in packs.values() for role in spec.get('roles', [])} | {reviewer.get('name')}
    for name in sorted(roles & set(WORKFLOW_NODES)):
        errors.append(f'{CATALOG}: role name {name} is taken by a workflow node')
    workflow = catalog.get('workflow')
    workflow = workflow if isinstance(workflow, dict) else {}
    columns = workflow.get('columns')
    names = list(columns.values()) if isinstance(columns, dict) else []
    if (not isinstance(columns, dict) or sorted(columns) != ['accepted', 'ready'] or len(set(map(str, names))) != 2
            or not all(isinstance(name, str) and name.strip() for name in names)):
        errors.append(f'{CATALOG}: workflow needs two distinct column names, ready and accepted')
    if type(workflow.get('returns')) is not int or not 1 <= workflow['returns'] <= 10:
        errors.append(f'{CATALOG}: workflow returns must be a whole number from 1 to 10')
    if type(workflow.get('concurrent_runs')) is not int or workflow['concurrent_runs'] < 1:
        errors.append(f'{CATALOG}: workflow concurrent_runs must be a whole number of at least 1')
    return errors


def plain_yaml(value):
    """True when YAML reads the unquoted value as this same string, as clients parse frontmatter."""
    return not (value[:1] in '-?:,[]{}#&*!|>\'"%@` \t' or value.endswith((':', ' ', '\t'))
                or ': ' in value or ' #' in value or '\t' in value)


def validate(root=ROOT):
    catalog = load_catalog(root)
    names = tuple(sorted(catalog.get('skills', {})))
    errors = []
    if sorted(p.name for p in (root / 'skills').iterdir() if p.is_dir()) != list(names):
        errors.append(f'skills/ must contain exactly the skills declared in {CATALOG}.')
    for name in names:
        path = root / 'skills' / name / 'SKILL.md'
        text = path.read_text(encoding='utf-8') if path.is_file() else ''
        match = re.match(r'---\nname: ([a-z0-9-]+)\ndescription: ([^\n]+)\n---\n', text)
        if not match or match[1] != name or not 1 <= len(match[2]) <= 1024:
            errors.append(f'Invalid portable frontmatter: {path}')
        elif not plain_yaml(match[2]):
            errors.append(f'Description is not plain YAML (no ": ", " #" or leading indicator): {path}')
    for path in (root / 'skills').rglob('*.md'):
        text = path.read_text(encoding='utf-8')
        for link in re.findall(r'\]\(([^)#]+)(?:#[^)]*)?\)', text):
            if '://' not in link:
                target = (path.parent / link).resolve()
                if not target.is_relative_to((root / 'skills').resolve()) or not target.is_file():
                    errors.append(f'Broken or nonportable link: {path}: {link}')
    for path in sorted((root / 'skills').rglob('*.md')):
        text = path.read_text(encoding='utf-8')
        for forbidden in ('run_in_background:', 'subagent_type:', 'Companion check', 'npx skills add', 'antislop.md', '\u2014'):
            if forbidden in text:
                errors.append(f'Client-specific/legacy dependency or em dash in {path}: {forbidden!r}')
    for required in ('preferences/COMMON.md', 'NOTICE.md', 'sources.json', 'licenses/MIT.txt'):
        if not (root / required).is_file():
            errors.append(f'Missing {required}')
    errors += catalog_errors(root, catalog)
    if errors:
        raise Conflict('\n'.join(errors))
    return catalog


def desired(clients, root=ROOT):
    result = {}
    notice = (root / 'NOTICE.md').read_bytes() + b'\n' + (root / 'licenses/MIT.txt').read_bytes()
    for client in sorted(clients):
        skills, rules = layout(client)
        for name in skill_names(root):
            for path in sorted((root / 'skills' / name).rglob('*')):
                rel = path.relative_to(root / 'skills')
                if path.is_file() and '__pycache__' not in rel.parts and path.suffix != '.pyc':
                    result[f'{skills}/{rel.as_posix()}'] = ('file', path.read_bytes(), client)
            result[f'{skills}/{name}/NOTICE.txt'] = ('file', notice, client)
        prefs = (root / 'preferences/COMMON.md').read_bytes().rstrip(b'\r\n')
        result[rules] = ('block', START + b'\n' + prefs + b'\n' + END + b'\n', client)
    return result


def inspect_duplicates(home, managed, root=ROOT):
    roots = ('.claude/skills', '.agents/skills', '.codex/skills', '.config/opencode/skills')
    names = skill_names(root)
    problems = []
    for rel in roots:
        directory = safe_path(home, rel)
        if not directory.exists():
            continue
        for skill in directory.glob('*/SKILL.md'):
            key = skill.relative_to(home).as_posix()
            name_match = re.search(r'^name:\s*[\'"]?([\w-]+)', skill.read_text(encoding='utf-8-sig'), re.M)
            name = name_match[1] if name_match else skill.parent.name
            if (name in names or name in LEGACY or skill.parent.name in names + LEGACY) and key not in managed:
                problems.append(f'Unmanaged overlapping skill: {skill}')
    if problems:
        raise Conflict('\n'.join(problems) + '\nArchive/disable these outside discovery paths before installing. Nothing was changed.')


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='.personal-skills-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def prepare(home, action, clients, root=ROOT):
    state_path = safe_path(home, '.personal-dev-skills/state.json')
    original_state = read(state_path)
    state = json.loads(original_state) if original_state else {'version': 1, 'clients': [], 'files': {}}
    if state.get('version') != 1:
        raise Conflict('Unsupported manifest version')
    registered = set(state['clients'])
    if not registered <= set(CLIENTS):
        raise Conflict('Invalid registered clients')
    # Never trust a changed manifest to nominate arbitrary files for deletion.
    owned_names = managed_names(root)
    for rel, entry in state['files'].items():
        client = entry['client']
        if client not in registered:
            raise Conflict(f'Invalid owner: {rel}')
        folder, rules = layout(client)
        valid_file = any(rel.startswith(f'{folder}/{name}/') for name in owned_names)
        if not ((entry['kind'] == 'file' and valid_file) or (entry['kind'] == 'block' and rel == rules)):
            raise Conflict(f'Invalid managed destination: {rel}')
        safe_path(home, rel)
    chosen = set(clients)
    target = registered | chosen if action == 'install' else registered - chosen
    if action == 'check':
        if not registered or (chosen and not chosen <= registered):
            raise Conflict('Requested clients are not installed')
        target = registered
    wanted = {} if action == 'uninstall' else desired(target, root)
    if action != 'uninstall':
        validate(root)
        inspect_duplicates(home, state['files'], root)
    changes, records = {}, {}
    for rel in sorted(set(wanted) | set(state['files'])):
        path = safe_path(home, rel)
        before = read(path)
        old = state['files'].get(rel)
        spec = wanted.get(rel)
        if old:
            if old['kind'] == 'file':
                if before is None or digest(before) != old['sha256']:
                    raise Conflict(f'Managed file changed or missing: {path}')
                base = None
            else:
                token = base64.b64decode(old['token'])
                if before is None or before.count(START) != 1 or before.count(END) != 1 or before.count(token) != 1:
                    raise Conflict(f'Managed preferences changed: {path}')
                base = before.replace(token, b'', 1)
        else:
            base = before
        if action == 'uninstall' and old['client'] in target:
            records[rel] = old
            continue
        if spec:
            kind, content, client = spec
            if kind == 'file':
                if old is None and before is not None:
                    raise Conflict(f'Will not adopt/overwrite existing file: {path}')
                after = content
                records[rel] = {'kind': kind, 'client': client, 'sha256': digest(content)}
            else:
                if old is None and base and (START in base or END in base):
                    raise Conflict(f'Unmanaged preference markers: {path}')
                # Reinsert at the same location to preserve external edits byte-for-byte.
                if old:
                    previous = base64.b64decode(old['token'])
                    prefix = previous[:previous.index(START)]
                    token = prefix + content
                    after = before.replace(previous, token, 1)
                else:
                    token = (b'\n\n' if base else b'') + content
                    after = (base or b'') + token
                records[rel] = {'kind': kind, 'client': client, 'sha256': digest(token),
                                'token': base64.b64encode(token).decode(),
                                'existed': old['existed'] if old else before is not None}
        else:
            after = base
            if old['kind'] == 'block' and not after and not old['existed']:
                after = None
        if before != after:
            changes[path] = (before, after)
    new_state = json.dumps({'version': 1, 'clients': sorted(target), 'files': records}, indent=2).encode() + b'\n'
    if action == 'check':
        if changes:
            raise Conflict('Installed collection differs from source; run install to update:\n' + '\n'.join(map(str, changes)))
    elif new_state != original_state:
        changes[state_path] = (original_state, new_state)
    return changes, target


def transact(home, changes, lock_rel='.personal-dev-skills/install.lock'):
    if not changes:
        return
    lock = safe_path(home, lock_rel)
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        handle = lock.open('xb')
    except FileExistsError:
        raise Conflict(f'Another installation or stale lock exists: {lock}') from None
    applied = []
    try:
        with handle:
            handle.write(str(os.getpid()).encode())
        for path, (before, _) in changes.items():
            safe_path(home, path.relative_to(home))
            if read(path) != before:
                raise Conflict(f'File changed after preflight: {path}')
        for path, (before, after) in changes.items():
            if after is None:
                path.unlink()
            else:
                atomic_write(path, after)
            applied.append((path, before))
    except BaseException:
        for path, before in reversed(applied):
            if before is None:
                path.unlink(missing_ok=True)
            else:
                atomic_write(path, before)
        raise
    finally:
        lock.unlink(missing_ok=True)


def role_skills(catalog, activities, ui):
    """Skills a role loads: its activities' skills, plus the UI skill when the project has a UI."""
    wanted = [skill for activity in activities for skill in catalog['activities'][activity]['skills']]
    if ui and any(catalog['activities'][a]['ui'] for a in activities):
        wanted.append(catalog['ui_skill'])
    ordered = list(dict.fromkeys(wanted))
    return [n for n in ordered if n in catalog['skills']], [n for n in ordered if n not in catalog['skills']]


def who(role):
    """How prose names a role: 'the coder', but 'QA' for short initialisms."""
    return role.upper() if len(role) <= 2 else f'the {role}'


def phrase(items):
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]


def skills_line(skills, missing):
    line = f'Skills: {phrase(["the pipeline skill"] + skills)}. Load no others.'
    if missing:
        line += (f' Not in the catalog yet: {", ".join(missing)}. Where your phases need them, '
                 'apply general judgment and say so in your answer.')
    return line


def fixer_index(run):
    """The role that builds behavior, where later steps send defects back; None when the run has none."""
    return next((i for i, role in enumerate(run) if 'implement' in role['activities']), None)


def phase_task(catalog, pack, run, index, skills, missing):
    """A phase step's task: its place in the run, its phases and its skills. The rules live in the pipeline skill."""
    activities = catalog['activities']
    names = [role['name'] for role in run]
    name = names[index]
    if len(names) == 1:
        where = 'You are its only phase.'
    elif index == 0:
        where = f'You run first, before {who(names[1])}.'
    elif index == len(names) - 1:
        where = f'You run last, after {who(names[index - 1])}.'
    else:
        where = f'You run after {who(names[index - 1])} and before {who(names[index + 1])}.'
    lines = [f"You are {who(name)} of the pipeline's pack of {pack}, one step of this It's a Plan agent workflow. "
             'Load the pipeline skill and follow it: it holds the common law and the rules for the issue, '
             'the branch, returns and your answer.',
             '', f'This workflow runs {phrase([who(n) for n in names])}, then the reviewer. {where}', '', 'You own:']
    lines += [f'- {activities[a]["title"]}: {activities[a]["summary"]}. '
              f"Its rules are in the pipeline skill's `references/activities/{a}.md`." for a in run[index]['activities']]
    others = [role for role in catalog['packs'][pack]['roles'] if role['name'] != name]
    if others:
        lines += ['', 'Not yours:'] + [f'- {phrase([activities[a]["title"] for a in role["activities"]])}, owned by {who(role["name"])}.'
                                       for role in others]
    duties = []
    if index == 0:
        duties.append("You run first: do the pipeline skill's Start before your phases.")
    fixer = fixer_index(run)
    if fixer is None:
        duties.append('No step of this workflow builds behavior: a behavior defect outside your phases is a question for the person.')
    elif index == fixer:
        duties.append("Later steps may send the work back to you: then work from their notes, as the pipeline skill's Returns says.")
    elif index > fixer:
        duties.append(f"A behavior defect outside your phases goes back to {who(names[fixer])}, as the pipeline skill's Returns says.")
    if index == len(names) - 1:
        duties.append("You are the last phase: finish with the pipeline skill's Pull request.")
    return '\n'.join(lines + [''] + duties + ['', skills_line(skills, missing)]) + '\n'


def review_task(pack, run, skills, missing):
    names = [role['name'] for role in run]
    fixer = fixer_index(run)
    lines = [f"You are the reviewer of this It's a Plan agent workflow, after {phrase([who(n) for n in names])} of the pack of {pack}. "
             "Load the pipeline skill and do its Review, with the rules of the review phase in its `references/activities/review.md`.", '']
    if fixer is None:
        lines.append('No step of this workflow builds behavior: with findings, request changes and leave the decision '
                     'to the person who marked the issue ready, as after two returns.')
    else:
        lines.append(f"Findings go back to {who(names[fixer])}, as the pipeline skill's Review says.")
    return '\n'.join(lines + ['', skills_line(skills, missing)]) + '\n'


INTEGRATE_TASK = ("A person accepted the issue's pull request and moved the issue to the accepted column. "
                  "Load the pipeline skill and do its Integrate, under the author's account.\n\n" + skills_line([], []) + '\n')


def workflow_note(columns):
    return (f'**Antes de activarlo**\n\n'
            '- Asigna a cada paso de fase el agente de su rol. Trabajan con la cuenta del autor.\n'
            '- El paso reviewer va con un agente que revisa con una cuenta de revisión, por defecto la del otro agente.\n'
            '- integrate va con el agente del coder, que fusiona con la cuenta del autor.\n'
            f'- Los disparadores se emparejan por nombre con las columnas «{columns["ready"]}» y «{columns["accepted"]}»; '
            'si el proyecto no las tiene, elige las que hagan ese papel.\n'
            '- Las reglas de cada paso están en la skill pipeline, instalada con `manage.py install` donde corre el runner.')


def node(node_id, kind, column, row, data):
    return {'id': node_id, 'type': kind, 'position': {'x': 400 * column, 'y': 250 * row}, 'data': data}


def edge(source, handle, target):
    return {'id': f'{source}-{handle}-{target}', 'source': source, 'sourceHandle': handle, 'target': target}


def check_workflow(document):
    """Limits that It's a Plan states for an imported workflow."""
    graph, problems = document['graph'], []
    ids = [item['id'] for item in graph['nodes']]
    if len(ids) > WORKFLOW_LIMITS['nodes'] or len(graph['edges']) > WORKFLOW_LIMITS['edges']:
        problems.append('too many nodes or edges')
    if len(set(ids)) != len(ids) or not all(NODE_ID.fullmatch(i) for i in ids):
        problems.append('node ids must be unique, with up to 64 letters, digits, "_" and "-"')
    for item in graph['edges']:
        if item['source'] not in ids or item['target'] not in ids:
            problems.append(f'edge {item["id"]} joins an unknown node')
    for item in graph['nodes']:
        if item['type'] == 'agent' and len(item['data']['task']) > WORKFLOW_LIMITS['task']:
            problems.append(f'task of {item["id"]} is too long')
    if len(document['name']) > WORKFLOW_LIMITS['name'] or len(document['description']) > WORKFLOW_LIMITS['description']:
        problems.append('name or description too long')
    if any(len(note['data']['text']) > WORKFLOW_LIMITS['note'] for note in graph['notes']):
        problems.append('note too long')
    if problems:
        raise Conflict('Workflow outside the limits of It\'s a Plan: ' + '; '.join(problems))


def plan_workflow(pack, ui=False, route=None, root=ROOT):
    """The It's a Plan import file of a pack's workflow, with the planned skills it leaves out."""
    catalog = validate(root)
    if pack not in catalog['packs']:
        raise Conflict(f'Unknown pack {pack}; choose {", ".join(sorted(catalog["packs"]))}')
    run = catalog['packs'][pack]['roles']
    if route is not None:
        routes = catalog.get('routes', {}).get(pack, {})
        if route not in routes:
            raise Conflict(f'Unknown route {route} for pack {pack}; ' + (f'choose {", ".join(sorted(routes))}' if routes else 'it has none'))
        run = [role for role in run if role['name'] in routes[route]]
    settings, missing = catalog['workflow'], set()
    columns, fixer = settings['columns'], fixer_index(run)
    nodes = [node('ready', 'trigger', 0, 0, {'trigger': 'status', 'title': columns['ready'], 'columnId': 1,
                                             'options': {'maxConcurrentRuns': settings['concurrent_runs']}})]
    edges, previous, handle = [], 'ready', 'out'
    for index, role in enumerate(run + [catalog['reviewer']]):
        skills, planned = role_skills(catalog, role['activities'], ui)
        missing.update(planned)
        if index < len(run):
            task = phase_task(catalog, pack, run, index, skills, planned)
        else:
            task = review_task(pack, run, skills, planned)
        titles = [catalog['activities'][a]['title'] for a in role['activities']]
        data = {'title': f'{role["name"]}: {phrase(titles)}', 'task': task}
        if fixer is not None and index > fixer:
            data['maxReturns'] = settings['returns']
        nodes.append(node(role['name'], 'agent', index + 1, 0, data))
        edges.append(edge(previous, handle, role['name']))
        if 'maxReturns' in data:
            edges.append(edge(role['name'], 'back', run[fixer]['name']))
        previous, handle = role['name'], 'success'
    nodes.append(node('accepted', 'trigger', 0, 1, {'trigger': 'status', 'title': columns['accepted'], 'columnId': 2}))
    nodes.append(node('integrate', 'agent', 1, 1, {'title': 'integrate: squash merge', 'task': INTEGRATE_TASK}))
    edges.append(edge('accepted', 'out', 'integrate'))
    label = f'paquete de {pack}' + (f', ruta {route}' if route else '')
    command = f'manage.py workflow --pack {pack}' + (f' --route {route}' if route else '') + (' --ui' if ui else '')
    document = {
        'format': WORKFLOW_FORMAT, 'version': 1,
        'name': f'Fases de desarrollo, {label}',
        'description': (f'Lleva una issue por las fases del {label} de swarm-forge cuando entra en «{columns["ready"]}», '
                        f'y la integra cuando entra en «{columns["accepted"]}». Generado con `{command}`.'),
        'graph': {'mode': 'steps', 'nodes': nodes, 'edges': edges,
                  'notes': [{'id': 'setup', 'position': {'x': 0, 'y': 500}, 'width': 640, 'height': 260,
                             'data': {'text': workflow_note(columns), 'color': 'yellow'}}]},
        'names': {'column': {'1': columns['ready'], '2': columns['accepted']}},
    }
    check_workflow(document)
    return document, sorted(missing)


def resolve_home(args):
    if args.home is None:
        for key in ('CODEX_HOME', 'CLAUDE_CONFIG_DIR', 'XDG_CONFIG_HOME', 'OPENCODE_CONFIG_DIR'):
            if os.environ.get(key):
                raise Conflict(f'{key} is set. Custom client roots are not managed; use standard roots or --home for an isolated sandbox.')
    home = (args.home or Path.home()).absolute()
    if home.is_symlink() or (hasattr(home, 'is_junction') and home.is_junction()):
        raise Conflict('Home must not be a link')
    return home.resolve()


def show(changes):
    for path, (before, after) in changes.items():
        verb = 'DELETE' if after is None else 'CREATE' if before is None else 'UPDATE'
        print(f'{verb} {path}')


def print_workflow(args, parser):
    if not args.pack:
        parser.error('workflow requires --pack')
    if args.client or args.home or args.dry_run:
        raise Conflict('workflow takes only --pack, --route and --ui; it prints the import file and writes nothing.')
    document, missing = plan_workflow(args.pack, args.ui, args.route)
    if missing:
        print('Planned skills not in the catalog yet, left out: ' + ', '.join(missing), file=sys.stderr)
    print(json.dumps(document, indent=2))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('validate', 'install', 'check', 'uninstall', 'run-opencode', 'workflow'))
    parser.add_argument('--client', action='append', choices=CLIENTS + ('all',), default=[])
    parser.add_argument('--home', type=Path, help='Isolated target home; defaults to the current user home')
    parser.add_argument('--dry-run', action='store_true', help='Preflight and display changes without writing')
    parser.add_argument('--pack', help='workflow: swarm-forge pack whose It\'s a Plan workflow to print, 2, 4 or 6')
    parser.add_argument('--route', help='workflow: a shorter route of the pack, as catalog.json declares it')
    parser.add_argument('--ui', action='store_true',
                        help='workflow: the project has a user interface; the phases that work on it also load the UI skill')
    args, forwarded = parser.parse_known_args(argv)
    try:
        if args.action != 'workflow' and (args.pack or args.route or args.ui):
            raise Conflict('--pack, --route and --ui only apply to workflow.')
        if args.action == 'validate':
            catalog = validate()
            print(f"Catalog valid: {len(catalog['skills'])} skills, {len(catalog.get('planned', {}))} planned, "
                  f"packs {', '.join(sorted(catalog['packs']))}; portable metadata and resolved references.")
            return 0
        if args.action == 'workflow':
            if forwarded:
                parser.error('unrecognized arguments: ' + ' '.join(forwarded))
            return print_workflow(args, parser)
        if args.action == 'run-opencode':
            if args.home or args.dry_run or args.client:
                raise Conflict('run-opencode accepts only arguments after --; install/check separately.')
            # Both flags cover older and newer OpenCode releases. No global env is changed.
            env = dict(os.environ, OPENCODE_DISABLE_EXTERNAL_SKILLS='1', OPENCODE_DISABLE_CLAUDE_CODE_SKILLS='1')
            executable = shutil.which('opencode')
            if not executable:
                raise Conflict('opencode is not on PATH')
            return subprocess.call([executable] + (forwarded[1:] if forwarded[:1] == ['--'] else forwarded), env=env)
        if forwarded:
            parser.error('unrecognized arguments: ' + ' '.join(forwarded))
        home = resolve_home(args)
        clients = set(CLIENTS if 'all' in args.client else args.client)
        if args.action in ('install', 'uninstall') and not clients:
            parser.error('--client is required for install/uninstall')
        changes, target = prepare(home, args.action, clients)
        show(changes)
        if not args.dry_run and args.action != 'check':
            transact(home, changes)
        print(('Preview' if args.dry_run else 'OK') + ': ' + ', '.join(sorted(target)))
        if 'opencode' in target and len(target) > 1:
            print('Use: python manage.py run-opencode -- [args] to avoid scanning Claude/Codex copies.')
        return 0
    except (Conflict, OSError, ValueError, KeyError) as error:
        print(f'ERROR: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
