"""Identify the Claude account/subscription in use (from Claude Code's global config)."""
from __future__ import annotations
import json
import os
from pathlib import Path

# Organization-owned plans are labeled by organization name; personal plans
# by the account's username.
_ORG_PLANS = {'team', 'enterprise'}


def _config_path() -> Path:
    cfg_dir = os.environ.get('CLAUDE_CONFIG_DIR')
    if cfg_dir:
        return Path(cfg_dir) / '.claude.json'
    return Path.home() / '.claude.json'


def _plan(org_type: str) -> str:
    """'claude_team' -> 'team', 'claude_pro' -> 'pro'."""
    t = org_type.strip().lower()
    return t.removeprefix('claude_')


def label() -> str | None:
    """Return a short label for the subscription in use, or None if unknown.

    e.g. "WireCell Team" for a team/enterprise organization, or
    "brett.viren Pro" for a personal plan (email reduced to its username).
    """
    try:
        with open(_config_path()) as f:
            acct = json.load(f).get('oauthAccount') or {}
    except (OSError, ValueError, AttributeError):
        return None
    if not isinstance(acct, dict):
        return None

    email = (acct.get('emailAddress') or '').strip()
    user = email.split('@', 1)[0] or (acct.get('displayName') or '').strip()
    org = (acct.get('organizationName') or '').strip()
    plan = _plan(acct.get('organizationType') or '')

    who = org if (plan in _ORG_PLANS and org) else user
    if not who:
        return None
    return f'{who} {plan.title()}' if plan else who
