import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from init_project import initialize
from event_logger import emit, read_events
from task_tracker import tasks_from
from generate_report import render


class ToolkitTests(unittest.TestCase):
    def test_init_preserves_existing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'AGENTS.md').write_text('existing')
            created, skipped = initialize(root)
            self.assertIn('AGENTS.md', skipped)
            self.assertEqual((root / 'AGENTS.md').read_text(), 'existing')
            self.assertTrue((root / 'docs/workflow/WORKFLOW.md').exists())
            self.assertTrue((root / 'docs/ROADMAP.md').exists())
            self.assertFalse(initialize(root)[0])

    def test_events_and_report(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            root = Path(directory)
            emit('TASK_START', 'T-1', 'Baseline', {'title': 'Baseline'}, root)
            emit('BLOCKER', 'T-1', 'Dependency missing', root=root)
            self.assertEqual(tasks_from(read_events(root))['T-1']['status'], 'blocked')
            emit('TASK_RESUME', 'T-1', 'Resolved', root=root)
            emit('BENCHMARK', 'T-1', 'Measured', {'runtime_ms': 10}, root)
            emit('TASK_DONE', 'T-1', 'Verified', {'commit': 'abc'}, root)
            events = read_events(root)
            self.assertEqual(len(events), 5)
            self.assertEqual(tasks_from(events)['T-1']['status'], 'done')
            report = render(events, root)
            self.assertIn('1 done', report)
            self.assertIn('runtime_ms', report)
            self.assertIn('abc', report)

    def test_cli_end_to_end(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            initialize(root)
            def run(script, *args):
                return subprocess.run([sys.executable, str(root / 'tools' / script), *args], check=True, capture_output=True, text=True)
            run('task_tracker.py', 'start', 'T-2', '--title', 'Compile')
            run('task_tracker.py', 'block', 'T-2', '--reason', 'missing tool')
            run('task_tracker.py', 'resume', 'T-2', '--reason', 'available')
            run('task_tracker.py', 'finish', 'T-2', '--result', 'Sample passed')
            self.assertIn('1 done', run('generate_report.py').stdout)
            self.assertEqual(len(list((root / 'tracking/reports').glob('*.md'))), 1)
            self.assertEqual(tasks_from(read_events(root))['T-2']['result'], 'Sample passed')


if __name__ == '__main__':
    unittest.main()
