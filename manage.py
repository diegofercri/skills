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
AGENT_CLIENTS = ('claude', 'codex')
AGENT_LAYOUT = {'claude': ('.claude/agents', '.md', '~/.claude/skills'),
                'codex': ('.codex/agents', '.toml', '~/.agents/skills')}
AGENT_MARK = 'personal-dev-skills:agent'
AGENT_LOCK = '.personal-dev-skills-agents.lock'
MARK_RE = re.compile(AGENT_MARK + r' pack=(?P<pack>\w+) role=(?P<role>[a-z][a-z0-9-]*) order=(?P<order>\d+) sha256=(?P<sha>[0-9a-f]{64})')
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
        if not (root / 'agents' / 'activities' / f'{name}.md').is_file():
            errors.append(f'Missing agents/activities/{name}.md')
    folder = root / 'agents' / 'activities'
    for orphan in sorted({p.stem for p in folder.glob('*.md')} - set(activities)) if folder.is_dir() else ():
        errors.append(f'agents/activities/{orphan}.md has no activity in {CATALOG}')
    for name, stack in catalog.get('stacks', {}).items():
        if stack.get('skill') not in known or not stack.get('detect'):
            errors.append(f'{CATALOG}: stack {name} needs a declared skill and detection patterns')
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
    for path in sorted((root / 'skills').rglob('*.md')) + sorted((root / 'agents').rglob('*.md')):
        text = path.read_text(encoding='utf-8')
        for forbidden in ('run_in_background:', 'subagent_type:', 'Companion check', 'npx skills add', 'antislop.md', '\u2014'):
            if forbidden in text:
                errors.append(f'Client-specific/legacy dependency or em dash in {path}: {forbidden!r}')
    for required in ('preferences/COMMON.md', 'NOTICE.md', 'sources.json', 'licenses/MIT.txt', 'agents/law.md'):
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


def detect_stacks(project, catalog):
    found = []
    for name, stack in catalog['stacks'].items():
        for pattern in stack['detect']:
            hits = sorted(project.glob(pattern))
            if 'contains' in stack:
                needle = stack['contains'].lower()
                hits = [path for path in hits if path.is_file()
                        and needle in path.read_text(encoding='utf-8', errors='replace').lower()]
            if hits:
                found.append(name)
                break
    return found


def role_skills(catalog, activities, stacks):
    """Skills a role preloads: its activities' skills, the UI skill, then stack skills."""
    wanted = [skill for activity in activities for skill in catalog['activities'][activity]['skills']]
    if any(catalog['activities'][a]['ui'] for a in activities) and any(catalog['stacks'][s]['ui'] for s in stacks):
        wanted.append(catalog['ui_skill'])
    if any(catalog['activities'][a]['stack'] for a in activities):
        wanted += [catalog['stacks'][s]['skill'] for s in stacks]
    ordered = list(dict.fromkeys(wanted))
    return [n for n in ordered if n in catalog['skills']], [n for n in ordered if n not in catalog['skills']]


def describe(catalog, pack, role):
    if role['name'] == catalog['reviewer']['name']:
        return ("Pipeline reviewer that reviews an issue's pull request without editing. "
                'Use only when the pipeline skill or the user asks for the review of an issue.')
    titles = [catalog['activities'][activity]['title'] for activity in role['activities']]
    owned = titles[0] if len(titles) == 1 else ', '.join(titles[:-1]) + ' and ' + titles[-1]
    return (f'Pipeline agent of the swarm-forge pack of {pack} that owns {owned}. '
            'Use only when the pipeline skill hands it an issue, never for ad-hoc tasks.')


def who(role):
    """How prose names a role: 'the coder', but 'QA' for short initialisms."""
    return role.upper() if len(role) <= 2 else f'the {role}'


def compose_prompt(root, catalog, pack, role, client, skills, missing):
    """Common law, role position, owned activity blocks, handoff format and skills."""
    activities = catalog['activities']
    order = [entry['name'] for entry in catalog['packs'][pack]['roles']]
    name = role['name']
    if name in order:
        at = order.index(name)
        receiver = 'the orchestrator' if at == len(order) - 1 else who(order[at + 1])
        if at == len(order) - 1:
            where = 'You run last' + (f', after {who(order[at - 1])}' if at else '') + '; the orchestrator opens the pull request after your handoff.'
        else:
            where = ('You run first' if at == 0 else f'You run after {who(order[at - 1])}') + f' and hand off to {receiver}.'
        intro = [f'# Role: {name}, pack of {pack}', '',
                 f'You are {who(name)} in the swarm-forge pack of {pack}, whose order is {", ".join(order)}. {where}']
    else:
        receiver = None
        intro = [f'# Role: {name}', '', 'You run outside the pack, on the pull request that the pipeline opens for an issue. You change nothing in the repository.']
    intro += ['', 'You own:'] + [f'- {activities[a]["title"]}: {activities[a]["summary"]}.' for a in role['activities']]
    others = [(a, entry['name']) for entry in catalog['packs'][pack]['roles'] if entry['name'] != name for a in entry['activities']]
    if receiver and others:
        intro += ['', 'Not yours:'] + [f'- {activities[a]["title"]}, owned by {who(owner)}.' for a, owner in others]
    blocks = [(root / 'agents' / 'activities' / f'{a}.md').read_text(encoding='utf-8').strip() for a in role['activities']]
    if receiver:
        note = (root / 'skills' / 'pipeline' / 'references' / 'handoff.md').read_text(encoding='utf-8')
        note = re.sub(r'(?m)^## ', '### ', note.split('\n', 1)[1].strip())
        handoff = f'## Handoff\n\nAddress your handoff to {receiver}. The orchestrator, not you, starts the next agent.\n\n{note}'
    else:
        handoff = "## Handoff\n\nEnd with your findings in the review skill's format. Whoever launched you posts them; you never post."
    folder_hint = AGENT_LAYOUT[client][2]
    listed = ', '.join(skills if client == 'claude' else [f'${skill}' for skill in skills]) or 'none'
    lead = 'Preloaded for you' if client == 'claude' else 'Use only these skills'
    section = (f'## Skills\n\n{lead}: {listed}. Their supporting files live under `{folder_hint}/<skill>/`; '
               'follow their relative links from there. Do not load other skills.')
    if missing:
        section += f'\n\nNot in the catalog yet: {", ".join(missing)}. Where your phase needs them, apply general judgment and say so in your handoff.'
    law = (root / 'agents' / 'law.md').read_text(encoding='utf-8').strip()
    return '\n\n'.join([law, '\n'.join(intro)] + blocks + [handoff, section]) + '\n'


def render_claude(name, description, tools, skills, defaults, prompt):
    front = ['---', f'name: {name}', f'description: {description}']
    if tools:
        front.append('tools: ' + ', '.join(tools))
    front.append('disallowedTools: Agent, Skill')
    if skills:
        front += ['skills:'] + [f'  - {skill}' for skill in skills]
    front += [f'{key}: {value}' for key, value in sorted(defaults.items())]
    return '\n'.join(front + ['---']) + '\n', '\n' + prompt


def render_codex(name, description, prompt, defaults, disabled):
    if "'''" in prompt:
        raise Conflict(f"Agent {name}: its instructions cannot contain ''' in TOML")
    lines = ['# Generated by manage.py agents. Edit the skills collection and regenerate.',
             f'name = {json.dumps(name)}', f'description = {json.dumps(description, ensure_ascii=False)}']
    lines += [f'{key} = {json.dumps(value, ensure_ascii=False)}' for key, value in sorted(defaults.items())]
    lines += ["developer_instructions = '''", prompt.rstrip('\n'), "'''", '', '[skills.bundled]', 'enabled = false']
    for path in disabled:
        lines += ['', '[[skills.config]]', f'path = {json.dumps(path, ensure_ascii=False)}', 'enabled = false']
    return '', '\n'.join(lines) + '\n'


def seal(head, body, client, pack, role, order):
    """Insert a marker whose hash detects later hand edits of the generated file."""
    fields = f'{AGENT_MARK} pack={pack} role={role} order={order} sha256={digest((head + body).encode())}'
    return head + (f'<!-- {fields} -->\n' if client == 'claude' else f'# {fields}\n') + body


def agent_status(data):
    """None for a file this tool did not generate; otherwise 'clean' or 'edited'."""
    text = data.decode('utf-8', errors='replace').replace('\r\n', '\n')
    match = MARK_RE.search(text)
    if not match:
        return None
    start = text.rfind('\n', 0, match.start()) + 1
    end = text.find('\n', match.end())
    rest = text[:start] + (text[end + 1:] if end != -1 else '')
    return 'clean' if digest(rest.encode()) == match['sha'] else 'edited'


def plan_agents(project, pack, clients, stacks, home, root=ROOT):
    catalog = validate(root)
    if pack not in catalog['packs']:
        raise Conflict(f'Unknown pack {pack}; choose {", ".join(sorted(catalog["packs"]))}')
    unknown = sorted(set(stacks) - set(catalog['stacks']))
    if unknown:
        raise Conflict('Unknown stack: ' + ', '.join(unknown))
    entries = [(index + 1, role) for index, role in enumerate(catalog['packs'][pack]['roles'])]
    entries.append((0, catalog['reviewer']))
    wanted, missing = {}, set()
    for client in sorted(clients):
        folder, extension, _ = AGENT_LAYOUT[client]
        defaults = catalog.get('defaults', {}).get(client, {})
        for order, role in entries:
            skills, planned = role_skills(catalog, role['activities'], stacks)
            missing.update(planned)
            prompt = compose_prompt(root, catalog, pack, role, client, skills, planned)
            description = describe(catalog, pack, role)
            if client == 'claude':
                head, body = render_claude(role['name'], description, role.get('tools'), skills, defaults, prompt)
            else:
                disabled = [str(home / '.agents' / 'skills' / name / 'SKILL.md')
                            for name in sorted(catalog['skills']) if name not in skills]
                head, body = render_codex(role['name'], description, prompt, defaults, disabled)
            wanted[f'{folder}/{role["name"]}{extension}'] = seal(head, body, client, pack, role['name'], order).encode()
    changes = {}
    for client in sorted(clients):
        folder, extension, _ = AGENT_LAYOUT[client]
        directory = safe_path(project, folder)
        for path in sorted(directory.glob(f'*{extension}')) if directory.is_dir() else ():
            rel = path.relative_to(project).as_posix()
            if rel in wanted or not path.is_file():
                continue
            before = path.read_bytes()
            status = agent_status(before)
            if status == 'edited':
                raise Conflict(f'Generated agent edited by hand: {path}. Move the change to the source, then restore or delete the file.')
            if status == 'clean':
                changes[safe_path(project, rel)] = (before, None)
    for rel, data in wanted.items():
        path = safe_path(project, rel)
        before = read(path)
        if before is not None:
            status = agent_status(before)
            if status is None:
                raise Conflict(f'Will not overwrite an agent this tool did not generate: {path}')
            if status == 'edited':
                raise Conflict(f'Generated agent edited by hand: {path}. Move the change to the source, then restore or delete the file.')
        if before != data:
            changes[path] = (before, data)
    return changes, sorted(missing)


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


def generate_agents(args, parser):
    if not args.pack or args.project is None:
        parser.error('agents requires --pack and --project')
    clients = set(AGENT_CLIENTS if 'all' in args.client else args.client)
    if not clients:
        parser.error('--client is required for agents')
    if clients - set(AGENT_CLIENTS):
        raise Conflict('Agents are generated for claude and codex; OpenCode agents are not supported yet.')
    project = args.project.absolute()
    if project.is_symlink() or not project.is_dir():
        raise Conflict(f'The project must be an existing folder, not a link: {project}')
    project = project.resolve()
    home = resolve_home(args)
    stacks = [] if 'none' in args.stack else list(dict.fromkeys(args.stack)) or detect_stacks(project, load_catalog())
    changes, missing = plan_agents(project, args.pack, clients, stacks, home)
    print('Stacks: ' + (', '.join(stacks) or 'none'))
    if missing:
        print('Planned skills not in the catalog yet, left out: ' + ', '.join(missing))
    show(changes)
    if not args.dry_run:
        transact(project, changes, AGENT_LOCK)
    print(('Preview' if args.dry_run else 'OK') + f': pack {args.pack} for ' + ', '.join(sorted(clients)))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('validate', 'install', 'check', 'uninstall', 'run-opencode', 'agents'))
    parser.add_argument('--client', action='append', choices=CLIENTS + ('all',), default=[])
    parser.add_argument('--home', type=Path, help='Isolated target home; defaults to the current user home')
    parser.add_argument('--dry-run', action='store_true', help='Preflight and display changes without writing')
    parser.add_argument('--pack', help='agents: swarm-forge pack to generate, 2, 4 or 6')
    parser.add_argument('--project', type=Path, help='agents: project folder that receives the agents')
    parser.add_argument('--stack', action='append', default=[],
                        help='agents: stack skill to preload, repeatable, or none; detected from the project when omitted')
    args, forwarded = parser.parse_known_args(argv)
    try:
        if args.action != 'agents' and (args.pack or args.project or args.stack):
            raise Conflict('--pack, --project and --stack only apply to agents.')
        if args.action == 'validate':
            catalog = validate()
            print(f"Catalog valid: {len(catalog['skills'])} skills, {len(catalog.get('planned', {}))} planned, "
                  f"packs {', '.join(sorted(catalog['packs']))}; portable metadata and resolved references.")
            return 0
        if args.action == 'agents':
            if forwarded:
                parser.error('unrecognized arguments: ' + ' '.join(forwarded))
            return generate_agents(args, parser)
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
