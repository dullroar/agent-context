"""Offline checks for native session dispatch."""
from contextlib import redirect_stderr
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from agent_context import cli, core, resume
import test_cli


class ResumeTests(unittest.TestCase):
    setUp = test_cli.CliTests.setUp
    cli = test_cli.CliTests.cli

    def register(self, vendor, session):
        result = self.cli('register', '--producer', 'test', '--vendor', vendor,
                          '--session=' + session, '--project', 'git:example.invalid/team/repo',
                          '--title', 'Resume test', '--resume', 'do-not-execute',
                          '--wsl-path', '/wrong-directory')
        record_id, path = result.stdout.rstrip().split('\t', 1)
        return record_id, Path(path)

    @unittest.skipIf(os.name == 'nt', 'uses a POSIX shebang to exercise process replacement')
    def test_handoff_arguments_cwd_streams_exit_and_read_only(self):
        launch_dir = Path(self.temp.name) / 'bin with spaces'
        launch_dir.mkdir()
        self.env['PATH'] = str(launch_dir) + os.pathsep + self.env['PATH']
        session = 'A 日本語 "quoted" \'value\' ; $(not-a-command) *'
        for vendor, arguments in (
            ('claude', ['--resume', session]),
            ('codex', ['resume', session]),
            ('copilot', ['--resume=' + session]),
        ):
            with self.subTest(vendor=vendor):
                executable = launch_dir / vendor
                executable.write_text(
                    '#!/usr/bin/env python3\nimport json, os, sys\n'
                    'print(json.dumps([sys.argv[1:], os.getcwd(), sys.stdin.readline().strip()]))\n'
                    'sys.exit(37)\n', encoding='utf-8')
                executable.chmod(0o700)
                record_id, path = self.register(vendor.upper(), session)
                original = path.read_bytes()
                result = subprocess.run(
                    [sys.executable, '-m', 'agent_context', 'resume', record_id[4:16]],
                    cwd=self.temp.name, input='terminal input\n', text=True, encoding='utf-8',
                    capture_output=True, env=self.env, check=False, timeout=15)
                self.assertEqual(result.returncode, 37, result.stderr)
                self.assertEqual(json.loads(result.stdout),
                                 [arguments, str(Path(self.temp.name).resolve()), 'terminal input'])
                self.assertEqual(path.read_bytes(), original)

    def test_unsafe_values_and_unknown_vendor_fail_before_executable_lookup(self):
        for value in ('--continue', ' -r', '/tmp/transcript.jsonl', r'C:\data\session.jsonl', '../session.jsonl'):
            record_id, _ = self.register('claude', value)
            self.assertIn('cannot be passed safely', self.cli('resume', record_id, expected=1).stderr)
        record_id, _ = self.register('other', 'session')
        self.assertIn('supports only', self.cli('resume', record_id, expected=1).stderr)

    @unittest.skipIf(os.name == 'nt', 'requires a POSIX pseudo-terminal')
    def test_native_program_inherits_pseudoterminal_and_signal_exit(self):
        import pty
        import signal

        launch_dir = Path(self.temp.name) / 'pty-bin'
        launch_dir.mkdir()
        executable = launch_dir / 'codex'
        executable.write_text(
            '#!/usr/bin/env python3\nimport os, signal\n'
            'print(int(os.isatty(0) and os.isatty(1)), flush=True)\n'
            'os.kill(os.getpid(), signal.SIGTERM)\n', encoding='utf-8')
        executable.chmod(0o700)
        self.env['PATH'] = str(launch_dir) + os.pathsep + self.env['PATH']
        record_id, _ = self.register('codex', 'synthetic')
        master, slave = pty.openpty()
        try:
            result = subprocess.run([sys.executable, '-m', 'agent_context', 'resume', record_id],
                                    stdin=slave, stdout=slave, stderr=subprocess.PIPE,
                                    env=self.env, check=False, timeout=15)
            self.assertEqual(result.returncode, -signal.SIGTERM, result.stderr)
            self.assertEqual(os.read(master, 128).strip(), b'1')
        finally:
            os.close(slave)
            os.close(master)

    def test_ambiguous_missing_and_malformed(self):
        record_id, _ = self.register('codex', 'synthetic')
        self.register('claude', 'synthetic')
        self.assertIn('matched 2 records', self.cli('resume', 'acr_', expected=1).stderr)
        self.assertIn('matched 0 records', self.cli('resume', 'missing', expected=1).stderr)
        (self.root / 'malformed.md').write_text('invalid', encoding='utf-8')
        self.assertIn('invalid records', self.cli('resume', record_id, expected=1).stderr)

    def test_missing_and_failed_executable(self):
        for found in (None, '/missing/codex'):
            with self.subTest(found=found), patch.object(resume.os, 'name', 'posix'), \
                    patch.object(resume.shutil, 'which', return_value=found), \
                    patch.object(resume.os, 'execv', side_effect=OSError('missing')):
                with self.assertRaisesRegex(core.RegistryError, 'not found on PATH|could not launch'):
                    resume.launch({'vendor': 'codex', 'session': 'synthetic'})

    def test_windows_dispatch_is_native_not_a_shell(self):
        path = os.path.join(self.temp.name, 'copilot.exe')
        with patch.object(resume.os, 'name', 'nt'), \
                patch.object(resume.os, 'get_exec_path', return_value=['relative', self.temp.name]), \
                patch.object(resume.shutil, 'which', return_value=path) as which, \
                patch.object(resume.subprocess, 'call', return_value=29) as child:
            self.assertEqual(resume.launch({'vendor': 'copilot', 'session': 'existing name'}), 29)
        which.assert_called_once_with(path)
        child.assert_called_once_with([path, '--resume=existing name'])

    def test_unavailable_lookup_is_zero_and_does_not_launch(self):
        record_id, path = self.register('codex', 'synthetic')
        original_stat = Path.stat

        def sharing_denied(candidate, *args, **kwargs):
            if candidate == path:
                raise PermissionError('sharing denied')
            return original_stat(candidate, *args, **kwargs)

        error = io.StringIO()
        with patch.object(Path, 'stat', sharing_denied), patch.object(resume, 'launch') as launch, redirect_stderr(error):
            self.assertEqual(cli.run(cli.parser().parse_args(['resume', record_id]), self.root), 0)
        launch.assert_not_called()
        self.assertIn('no session launched; cannot establish a unique ID', error.getvalue())
