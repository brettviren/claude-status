"""Entry point: python -m claude_status (or the claude-status script)."""
from __future__ import annotations
import argparse
import os
import sys
import time

from . import config as cfg_mod
from . import env_counts, features as features_mod, git_status, install as install_mod, render, stdin as stdin_mod, transcript


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='claude-status',
        description="Show information about your current claude usage as a Claude Code status line.",
    )
    parser.add_argument('--test', action='store_true',
                         help='render with synthetic data instead of reading stdin')

    subparsers = parser.add_subparsers(dest='command')
    install_parser = subparsers.add_parser(
        'install',
        help='set the "statusLine" setting to use claude-status',
    )
    install_parser.add_argument(
        '--user', action='store_true',
        help='install into ~/.claude/settings.json instead of ./.claude/settings.json',
    )

    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    if args.command == 'install':
        path = install_mod.install(user=args.user)
        print(f'[claude-status] statusLine set in {path}')
        return

    if args.test:
        _run_test()
        return

    cfg = cfg_mod.load()

    raw = stdin_mod.read_stdin()
    if raw is None:
        # No stdin — Claude Code is verifying the command works.
        print('[claude-status] Initializing...')
        return

    stdin   = stdin_mod.parse(raw)
    txcript = transcript.parse(stdin.transcript_path)
    git     = git_status.get(stdin.cwd) if stdin.cwd else None
    counts  = env_counts.count(stdin.cwd)
    feats   = features_mod.check()

    render.render(stdin, txcript, git, counts, feats, cfg)


def _run_test() -> None:
    """Render with a synthetic payload built from the current environment."""
    cwd = os.getcwd()

    # Find the most recent transcript for this project, if any.
    import glob
    claude_dir = os.environ.get('CLAUDE_CONFIG_DIR', os.path.expanduser('~/.claude'))
    slug = cwd.replace('/', '-')
    pattern = os.path.join(claude_dir, 'projects', slug, '*.jsonl')
    transcripts = sorted(glob.glob(pattern))
    tx_path = transcripts[-1] if transcripts else ''

    raw = {
        'transcript_path': tx_path,
        'cwd': cwd,
        'model': {
            'id': 'claude-sonnet-4-6',
            'display_name': 'Claude Sonnet 4.6',
        },
        'effort': {'level': 'high'},
        'context_window': {
            'context_window_size': 200000,
            'used_percentage': 38,
            'current_usage': {
                'input_tokens': 68000,
                'cache_creation_input_tokens': 4000,
                'cache_read_input_tokens': 4000,
            },
        },
        'rate_limits': {
            'five_hour': {
                'used_percentage': 42,
                'resets_at': time.time() + 7200,
            },
            'seven_day': {
                'used_percentage': 15,
                'resets_at': time.time() + 86400 * 5,
            },
        },
    }

    cfg     = cfg_mod.load()
    stdin   = stdin_mod.parse(raw)
    txcript = transcript.parse(stdin.transcript_path)
    git     = git_status.get(stdin.cwd)
    counts  = env_counts.count(stdin.cwd)
    feats   = features_mod.check()

    render.render(stdin, txcript, git, counts, feats, cfg)


if __name__ == '__main__':
    main()
