# -*- coding: utf-8 -*-
import os
import subprocess
import sys
import unittest


class CommandLineTest(unittest.TestCase):
    def run_cli(self, args, data):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        process = subprocess.Popen([sys.executable] + args, cwd=root,
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        output, _ = process.communicate(data)
        self.assertEqual(process.returncode, 0)
        return output

    def test_redirected_streams(self):
        # Isolate the descriptors so a regression cannot close the test runner's.
        script = r"""
import io
import os
import sys
from opencc.__main__ import main

sys.stdin = io.StringIO(u'\u958b\u653e')
sys.stdout = io.StringIO()
main()
sys.stdin.seek(0)
os.fstat(0)
os.write(1, sys.stdout.getvalue().encode('utf-8'))
"""
        result = self.run_cli(['-c', script, '-c', 't2s'], b'ignored')
        self.assertEqual(result, u'开放'.encode('utf-8'))

    def test_buffered_streams(self):
        # The first read may have already decoded the remaining input.
        script = r"""
import io
import os
import sys
from opencc.__main__ import main

sys.stdin = io.TextIOWrapper(io.BytesIO(u' \u958b\u653e'.encode('utf-8')), encoding='utf8')
sys.stdout = io.TextIOWrapper(io.BytesIO(), encoding='utf8')
sys.stdin.read(1)
sys.stdout.write(u'prefix: ')
main()
sys.stdout.flush()
os.write(1, sys.stdout.buffer.getvalue())
"""
        result = self.run_cli(['-c', script, '-c', 't2s'], b'')
        self.assertEqual(result, u'prefix: 开放'.encode('utf-8'))

    def test_pipe_encodings(self):
        args = ['-m', 'opencc', '-c', 't2s', '--in-enc', 'utf-16-le',
                '--out-enc', 'gb18030']
        result = self.run_cli(args, u'開放'.encode('utf-16-le'))
        self.assertEqual(result, u'开放'.encode('gb18030'))


if __name__ == '__main__':
    unittest.main()
