"""Hand a selected session pointer to a known native CLI."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import unicodedata

from .core import RegistryError


def command(native):
    vendor = native['vendor'].casefold()
    session = native['session']
    if vendor not in {'claude', 'codex', 'copilot'}:
        raise RegistryError('resume supports only the claude, codex, and copilot CLI vendors')
    # Claude's resume flag also accepts transcript paths. Never pass one, or
    # allow an opaque value to be parsed as a flag or as a missing argument.
    if (not session.strip() or session.lstrip().startswith('-')
            or any(c in session for c in '/\\:') or session in {'.', '..'}
            or any(unicodedata.category(c) in {'Cc', 'Cs'} for c in session)):
        raise RegistryError('native session ID cannot be passed safely as a CLI argument')

    if vendor == 'codex':
        return [vendor, 'resume', session]
    if vendor == 'copilot':
        return [vendor, '--resume=' + session]
    return [vendor, '--resume', session]


def launch(native):
    argv = command(native)
    if os.name == 'nt':
        # Do not allow the implicit current-directory search or batch shims.
        executable = next((found for directory in os.get_exec_path()
                           if os.path.isabs(directory)
                           and (found := shutil.which(os.path.join(directory, argv[0] + '.exe')))), None)
        if executable is None:
            raise RegistryError(f'{argv[0]} native .exe not found on PATH; command shims are unsupported')
    else:
        executable = shutil.which(argv[0])
    if not executable:
        raise RegistryError(f'{argv[0]} CLI executable not found on PATH')

    sys.stdout.flush()
    sys.stderr.flush()
    try:
        if os.name != 'nt':
            # Replacing this process preserves the terminal, job-control
            # signals, and exit status without a supervising parent.
            os.execv(executable, argv)
        return subprocess.call([executable, *argv[1:]])
    except KeyboardInterrupt:
        return 130
    except (OSError, UnicodeError, ValueError) as exc:
        raise RegistryError(f'could not launch the {argv[0]} CLI: {exc}') from exc
