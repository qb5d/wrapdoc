import tempfile
import unittest
from pathlib import Path

from wrapdoc.cli import main
from wrapdoc.store import connect, recent_runs, record_run
from wrapdoc.wrap import summarize, wrap_document

SAMPLE = '''# Notes

Webhook payloads arrive as one long line of json, which makes review painful.
The wrapper should reflow that paragraph but leave the payload sample alone.

```json
{"id": "evt_1", "type": "invoice.paid", "data": {"amount": 1200}}
```

Indented samples stay untouched as well.
'''


class WrapDocumentTest(unittest.TestCase):
    def test_long_paragraph_is_wrapped(self):
        out = wrap_document('word ' * 40, width=40)
        for line in out.splitlines():
            self.assertLessEqual(len(line), 40)

    def test_code_block_is_kept(self):
        out = wrap_document(SAMPLE, width=40)
        self.assertIn('{"id": "evt_1", "type": "invoice.paid", "data": {"amount": 1200}}', out)

    def test_heading_stays_on_one_line(self):
        out = wrap_document(SAMPLE, width=20)
        self.assertIn('# Notes', out)

    def test_summary_counts_blocks(self):
        stats = summarize(SAMPLE, 40)
        self.assertEqual(stats['code_blocks'], 1)
        self.assertGreaterEqual(stats['paragraphs'], 2)


class StoreTest(unittest.TestCase):
    def test_record_and_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            conn = connect(Path(tmp) / 'runs.sqlite3')
            record_run(conn, 'notes.md', 88, {'paragraphs': 3, 'code_blocks': 1})
            rows = recent_runs(conn)
            self.assertEqual(rows[0]['source'], 'notes.md')
            self.assertEqual(rows[0]['width'], 88)


class CliTest(unittest.TestCase):
    def test_check_reports_clean_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'notes.md'
            path.write_text('short line\n', encoding='utf-8')
            code = main([str(path), '--db', str(Path(tmp) / 'runs.sqlite3'), '--check'])
            self.assertEqual(code, 0)

    def test_check_flags_changed_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'notes.md'
            path.write_text('word ' * 40 + '\n', encoding='utf-8')
            code = main([
                str(path),
                '--width', '40',
                '--db', str(Path(tmp) / 'runs.sqlite3'),
                '--check',
            ])
            self.assertEqual(code, 1)
