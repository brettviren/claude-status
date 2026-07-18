"""Install claude-status as the statusLine command in Claude Code settings."""
from __future__ import annotations
import json
import os
from pathlib import Path

STATUS_LINE = {
    'type': 'command',
    'command': 'claude-status',
}


def settings_path(user: bool) -> Path:
    if user:
        base = Path(os.environ.get('CLAUDE_CONFIG_DIR', Path.home() / '.claude'))
    else:
        base = Path.cwd() / '.claude'
    return base / 'settings.json'


def install(user: bool = False) -> Path:
    """Set the "statusLine" key in the relevant settings.json, preserving
    everything else already there. Returns the path written."""
    path = settings_path(user)
    path.parent.mkdir(parents=True, exist_ok=True)

    settings = {}
    if path.exists():
        try:
            settings = json.loads(path.read_text())
        except Exception:
            settings = {}

    settings['statusLine'] = STATUS_LINE
    path.write_text(json.dumps(settings, indent=2) + '\n')
    return path
