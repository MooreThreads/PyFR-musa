import hashlib
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

from pyfr.inifile import Inifile


_compare = runpy.run_path(
    str(Path(__file__).parents[2] / 'tools' / 'pyfr-c3-compare.py')
)


class CrossBackendConfigTests(unittest.TestCase):
    effective_text = '''
[backend]
precision = double

[solver]
order = 3

[backend-openmp]
cc = retained-gcc
cflags = retained-flags
'''
    cpu_text = '''
[backend]
precision = double
annotate = False

[solver]
order = 3

[backend-openmp]
cc = retained-gcc
cflags = retained-flags
alignb = 64
n-soa = 1
schedule = static
'''
    musa_text = '''
[backend]
precision = double

[solver]
order = 3

[backend-openmp]
cc = retained-gcc
cflags = retained-flags

[backend-musa]
device-id = local-rank
mpi-type = standard
gimmik-nkerns = 8
gimmik-nbench = 5
mublas-nkerns = 512
cflags =
'''

    def setUp(self):
        self.effective = Inifile(self.effective_text)
        self.cpu = self.cpu_text.encode()
        self.expected_cpu_hash = hashlib.sha256(self.cpu).hexdigest()

    def compare(self, musa):
        globals_ = _compare['require_resolved_config'].__globals__
        with patch.dict(globals_, {
            'RESOLVED_CONFIG_SHA256': self.expected_cpu_hash,
        }):
            return _compare['require_semantic_configs'](
                self.cpu, musa.encode(), self.effective
            )

    def test_only_enumerated_backend_representation_difference_passes(self):
        result = self.compare(self.musa_text)

        self.assertEqual(result['backend_neutral'],
                         'exact section/option/value equality')
        self.assertEqual(result['musa_backend_defaults'],
                         _compare['MUSA_BACKEND_DEFAULTS'])

    def test_backend_neutral_option_change_fails(self):
        mutated = self.musa_text.replace('order = 3', 'order = 4')

        with self.assertRaisesRegex(SystemExit, 'solver/order'):
            self.compare(mutated)

    def test_unexpected_backend_option_fails(self):
        mutated = self.musa_text.replace(
            'cflags =\n', 'cflags =\nunexpected-option = enabled\n'
        )

        with self.assertRaisesRegex(SystemExit, 'backend-musa options'):
            self.compare(mutated)


if __name__ == '__main__':
    unittest.main()
