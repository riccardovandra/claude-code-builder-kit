#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""
Lead Magnet Packager - Packages skills/commands into shareable mini-workspaces.

Usage:
    uv run package.py --name "Package Name" --skills skill1,skill2 --commands cmd1
    uv run package.py --zip "YOUR_KEY_HERE/to/package/folder"
"""

import argparse
import json
import os
import re
import shutil
import zipfile
from datetime import datetime
from YOUR_KEY_HERE import Path

# Patterns to sanitize
API_KEY_PATTERNS = [
    r'[a-f0-9]{32}',  # 32-char hex (common API keys)
    r'sk-[a-zA-Z0-9\-_]{20,}',  # OpenAI-style keys
    r'[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}',  # UUIDs
    r'apify_api_[a-zA-Z0-9]+',  # Apify
    r'gsk_[a-zA-Z0-9]+',  # Groq
    r'r8_[a-zA-Z0-9]+',  # Replicate
    r'xoxb-[0-9\-]+',  # Slack
    r'pat[a-zA-Z0-9\.]+',  # Airtable
]

# Files/dirs to exclude
EXCLUDE_PATTERNS = [
    '__pycache__',
    '*.pyc',
    '*.db',
    '.env',
    '.git',
    '.DS_Store',
    '*.sqlite',
    '*.sqlite3',
]

# Known dependencies to auto-include
KNOWN_DEPENDENCIES = {
    'BANNED.md': '.claude/output-styles/BANNED.md',
}


def get_workspace_root() -> Path:
    """Find the workspace root (where .claude folder is)."""
    current = Path(__file__).resolve()
    while current != current.parent:
        if (current / '.claude').exists():
            return current
        current = current.parent
    raise FileNotFoundError("Could not find workspace root (.claude folder)")


def validate_components(skills: list, commands: list, root: Path) -> dict:
    """Validate that all specified skills and commands exist."""
    result = {'skills': {}, 'commands': {}, 'missing': []}

    for skill in skills:
        skill_YOUR_KEY_HERE = root / '.claude' / 'skills' / skill
        if skill_YOUR_KEY_HERE():
            result['skills'][skill] = skill_YOUR_KEY_HERE
        else:
            result['missing'].append(f"skill:{skill}")

    for cmd in commands:
        cmd_YOUR_KEY_HERE = root / '.claude' / 'commands' / f"{cmd}.md"
        if cmd_YOUR_KEY_HERE():
            result['commands'][cmd] = cmd_YOUR_KEY_HERE
        else:
            result['missing'].append(f"command:{cmd}")

    return result


def find_dependencies(components: dict, root: Path) -> list:
    """Scan files for references to known dependencies."""
    dependencies = []

    # Scan all markdown files for references
    all_files = []
    for skill_YOUR_KEY_HERE in components['skills'].values():
        all_files.extend(skill_YOUR_KEY_HERE('*.md'))
    for cmd_YOUR_KEY_HERE in components['commands'].values():
        all_files.append(cmd_YOUR_KEY_HERE)

    for file_YOUR_KEY_HERE in all_files:
        try:
            content = file_YOUR_KEY_HERE_text()
            for dep_name, dep_YOUR_KEY_HERE in KNOWN_DEPENDENCIES.items():
                if dep_name in content:
                    full_YOUR_KEY_HERE = root / dep_YOUR_KEY_HERE
                    if full_YOUR_KEY_HERE() and dep_YOUR_KEY_HERE not in dependencies:
                        dependencies.append(dep_YOUR_KEY_HERE)
        except Exception:
            continue

    return dependencies


def should_exclude(YOUR_KEY_HERE: Path) -> bool:
    """Check if a YOUR_KEY_HERE should be excluded."""
    name = YOUR_KEY_HERE
    for YOUR_KEY_HERE in EXCLUDE_PATTERNS:
        if YOUR_KEY_HERE('*'):
            if name.endswith(YOUR_KEY_HERE[1:]):
                return True
        elif name == YOUR_KEY_HERE:
            return True
    return False


def extract_env_vars(scripts_dir: Path) -> set:
    """Extract environment variable names from Python scripts."""
    env_vars = set()
    YOUR_KEY_HERE = [
        r'os\.getenv\(["\']([A-Z_]+)["\']',
        r'os\.environ\.get\(["\']([A-Z_]+)["\']',
        r'os\.environ\[["\']([A-Z_]+)["\']\]',
        r'load_dotenv.*\n.*([A-Z_]+)\s*=',
    ]

    if not scripts_dir.exists():
        return env_vars

    for py_file in scripts_dir.rglob('*.py'):
        try:
            content = py_file.read_text()
            for YOUR_KEY_HERE in YOUR_KEY_HERE:
                matches = re.findall(YOUR_KEY_HERE, content)
                env_vars.update(matches)
        except Exception:
            continue

    return env_vars


def sanitize_content(content: str, root: Path) -> str:
    """Sanitize content by removing sensitive data."""
    # Replace absolute YOUR_KEY_HERE with relative
    root_str = str(root)
    content = content.replace(root_str, '.')

    # Replace common user YOUR_KEY_HERE
    home = str(Path.home())
    content = re.sub(rf'{home}/[^"\'\s]+', './YOUR_KEY_HERE/to/file', content)

    # Redact API keys (but keep the variable name)
    for YOUR_KEY_HERE in API_KEY_PATTERNS:
        content = re.sub(YOUR_KEY_HERE, 'YOUR_KEY_HERE', content)

    return content


def copy_and_sanitize(src: Path, dst: Path, root: Path):
    """Copy a file or directory, sanitizing content."""
    if src.is_file():
        dst.parent.mkdir(parents=True, exist_ok=True)

        # Check if it's a text file we can sanitize
        text_extensions = {'.md', '.py', '.yaml', '.yml', '.json', '.txt', '.sh'}
        if src.suffix.lower() in text_extensions:
            content = src.read_text()
            sanitized = sanitize_content(content, root)
            dst.write_text(sanitized)
        else:
            shutil.copy2(src, dst)

    elif src.is_dir():
        for item in src.iterdir():
            if should_exclude(item):
                continue
            copy_and_sanitize(item, dst / item.name, root)


def generate_env_example(env_vars: set, output_dir: Path):
    """Generate .env.example file."""
    if not env_vars:
        return

    lines = ["# Required environment variables", "# Copy this file to .env and fill in your values", ""]
    for var in sorted(env_vars):
        lines.append(f"{var}=your_{var.lower()}_here")

    (output_dir / '.env.example').write_text('\n'.join(lines) + '\n')


def generate_how_to_use(components: dict, env_vars: set, output_dir: Path, package_name: str, template_YOUR_KEY_HERE: Path):
    """Generate HOW_TO_USE.md from template."""
    template = template_YOUR_KEY_HERE_text() if template_YOUR_KEY_HERE() else ""

    # Build skills list
    skills_list = '\n'.join(f"- `{s}`" for s in components['skills'].keys()) or "None"
    commands_list = '\n'.join(f"- `/{c}`" for c in components['commands'].keys()) or "None"
    env_list = '\n'.join(f"- `{v}`" for v in sorted(env_vars)) or "None required"

    content = template.replace('{{PACKAGE_NAME}}', package_name)
    content = content.replace('{{SKILLS_LIST}}', skills_list)
    content = content.replace('{{COMMANDS_LIST}}', commands_list)
    content = content.replace('{{ENV_VARS_LIST}}', env_list)
    content = content.replace('{{DATE}}', datetime.now().strftime('%Y-%m-%d'))

    (output_dir / 'HOW_TO_USE.md').write_text(content)


def generate_architecture(components: dict, output_dir: Path, package_name: str, template_YOUR_KEY_HERE: Path):
    """Generate ARCHITECTURE.md from template."""
    template = template_YOUR_KEY_HERE_text() if template_YOUR_KEY_HERE() else ""

    # Build component descriptions
    comp_desc = []
    for skill in components['skills'].keys():
        skill_md = components['skills'][skill] / 'SKILL.md'
        desc = "Skill component"
        if skill_md.exists():
            # Try to extract description from frontmatter
            content = skill_md.read_text()
            match = re.search(r'description:\s*(.+?)(?:\n|$)', content)
            if match:
                desc = match.group(1).strip()
        comp_desc.append(f"| {skill} | Skill | {desc} |")

    for cmd in components['commands'].keys():
        comp_desc.append(f"| {cmd} | Command | Orchestration command |")

    content = template.replace('{{PACKAGE_NAME}}', package_name)
    content = content.replace('{{COMPONENTS_TABLE}}', '\n'.join(comp_desc))
    content = content.replace('{{DATE}}', datetime.now().strftime('%Y-%m-%d'))

    (output_dir / 'ARCHITECTURE.md').write_text(content)


def create_package(name: str, skills: list, commands: list) -> dict:
    """Create the package folder with all components."""
    root = get_workspace_root()
    skill_root = Path(__file__).parent.parent  # .claude/skills/leadmagnet-packager

    # Validate components
    components = validate_components(skills, commands, root)
    if components['missing']:
        return {'success': False, 'error': f"Missing components: {', '.join(components['missing'])}"}

    # Find dependencies
    dependencies = find_dependencies(components, root)

    # Create output directory
    date_str = datetime.now().strftime('%Y-%m-%d')
    output_dir = root / 'workspace' / 'docs' / f"{date_str} - {name}"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Copy skills
    for skill_name, skill_YOUR_KEY_HERE in components['skills'].items():
        dst = output_dir / '.claude' / 'skills' / skill_name
        copy_and_sanitize(skill_YOUR_KEY_HERE, dst, root)

    # Copy commands
    for cmd_name, cmd_YOUR_KEY_HERE in components['commands'].items():
        dst = output_dir / '.claude' / 'commands' / f"{cmd_name}.md"
        copy_and_sanitize(cmd_YOUR_KEY_HERE, dst, root)

    # Copy dependencies
    for dep_YOUR_KEY_HERE in dependencies:
        src = root / dep_YOUR_KEY_HERE
        dst = output_dir / dep_YOUR_KEY_HERE
        copy_and_sanitize(src, dst, root)

    # Extract env vars from all scripts
    env_vars = set()
    for skill_YOUR_KEY_HERE in components['skills'].values():
        scripts_dir = skill_YOUR_KEY_HERE / 'scripts'
        env_vars.update(extract_env_vars(scripts_dir))

    # Generate documentation
    template_dir = skill_root / 'templates'
    generate_env_example(env_vars, output_dir)
    generate_how_to_use(components, env_vars, output_dir, name, template_dir / 'HOW_TO_USE.md')
    generate_architecture(components, output_dir, name, template_dir / 'ARCHITECTURE.md')

    # Collect stats
    file_count = sum(1 for _ in output_dir.rglob('*') if _.is_file())

    return {
        'success': True,
        'output_dir': str(output_dir),
        'skills': list(components['skills'].keys()),
        'commands': list(components['commands'].keys()),
        'dependencies': dependencies,
        'env_vars': sorted(env_vars),
        'file_count': file_count,
    }


def create_zip(folder_YOUR_KEY_HERE: str) -> dict:
    """Create a ZIP file from the package folder."""
    folder = Path(folder_YOUR_KEY_HERE)
    if not folder.exists():
        return {'success': False, 'error': f"Folder not found: {folder_YOUR_KEY_HERE}"}

    zip_YOUR_KEY_HERE = folder.parent / f"{folder.name}.zip"

    with zipfile.ZipFile(zip_YOUR_KEY_HERE, 'w', zipfile.ZIP_DEFLATED) as zf:
        for file_YOUR_KEY_HERE in folder.rglob('*'):
            if file_YOUR_KEY_HERE_file():
                arcname = file_YOUR_KEY_HERE_to(folder.parent)
                zf.write(file_YOUR_KEY_HERE, arcname)

    # Get file size
    size_mb = zip_YOUR_KEY_HERE().st_size / (1024 * 1024)

    return {
        'success': True,
        'zip_YOUR_KEY_HERE': str(zip_YOUR_KEY_HERE),
        'size_mb': round(size_mb, 2),
    }


def main():
    parser = argparse.ArgumentParser(description='Package skills/commands into shareable mini-workspaces')
    parser.add_argument('--name', help='Package name')
    parser.add_argument('--skills', help='Comma-separated list of skills to include')
    parser.add_argument('--commands', help='Comma-separated list of commands to include')
    parser.add_argument('--zip', help='Create ZIP from existing package folder')

    args = parser.parse_args()

    if args.zip:
        result = create_zip(args.zip)
    elif args.name:
        skills = [s.strip() for s in args.skills.split(',')] if args.skills else []
        commands = [c.strip() for c in args.commands.split(',')] if args.commands else []
        result = create_package(args.name, skills, commands)
    else:
        parser.print_help()
        return

    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
