"""Command line entry point for wrapdoc."""

import argparse
import sys
from pathlib import Path

from .store import connect, recent_runs, record_run
from .wrap import summarize, wrap_document


def build_parser():
    parser = argparse.ArgumentParser(
        prog='wrapdoc',
        description='Wrap paragraphs and keep code blocks as written.',
    )
    parser.add_argument('path', nargs='?', help='markdown file to wrap; omit to read stdin')
    parser.add_argument('--width', type=int, default=88, help='target width in columns (default 88)')
    parser.add_argument('--db', default='wrapdoc.sqlite3', help='sqlite file used for run history')
    parser.add_argument('--history', action='store_true', help='print recent runs and exit')
    parser.add_argument('--check', action='store_true', help='exit 1 when the file would change')
    return parser


def read_input(path):
    if path is None or path == '-':
        return sys.stdin.read(), '<stdin>'
    return Path(path).read_text(encoding='utf-8'), path


def main(argv=None):
    args = build_parser().parse_args(argv)
    conn = connect(args.db)
    if args.history:
        for row in recent_runs(conn):
            print('{} {} width={} paragraphs={}'.format(
                row['created_at'], row['source'], row['width'], row['paragraphs']))
        return 0
    if args.width < 20:
        print('width must be at least 20', file=sys.stderr)
        return 2
    text, source = read_input(args.path)
    wrapped = wrap_document(text, args.width)
    stats = summarize(text, args.width)
    record_run(conn, source, args.width, stats)
    if args.check:
        return 0 if wrapped == text else 1
    sys.stdout.write(wrapped)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
