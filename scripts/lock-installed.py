"""Freeze an already installed dependency closure offline; never install/resolve online.

Locks describe this checked Windows Python3.12 environment. Linux image builds
still must prove wheel availability/compatibility with these exact versions.
"""
from importlib.metadata import distribution
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parents[1]


def inputs(path):
    result = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('-r '):
            result.extend(inputs(ROOT/line[3:]))
        else:
            result.append(Requirement(line))
    return result


def lock(source, destination):
    pending = [(item, '') for item in inputs(ROOT/source)]
    seen = set()
    pinned = {}
    while pending:
        requirement, parent_extra = pending.pop()
        if requirement.marker and not requirement.marker.evaluate({'extra': parent_extra}):
            continue
        name = canonicalize_name(requirement.name)
        installed = distribution(name)
        if requirement.specifier and installed.version not in requirement.specifier:
            raise RuntimeError(f'Installed {name} does not match {requirement.specifier}')
        pinned[name] = installed.version
        for extra in {'', *requirement.extras}:
            if (name, extra) in seen:
                continue
            seen.add((name, extra))
            pending.extend((Requirement(text), extra) for text in installed.requires or [])
    text = '# Offline lock from installed Windows Python3.12; Linux build verification pending.\n'
    text += '\n'.join(f'{name}=={version}' for name,version in sorted(pinned.items()))+'\n'
    (ROOT/destination).write_text(text)
    print(f'{destination}: {len(pinned)} exact installed packages')


if __name__ == '__main__':
    lock('requirements-runtime.txt', 'requirements-runtime.lock')
    lock('requirements-dev.txt', 'requirements-dev.lock')
