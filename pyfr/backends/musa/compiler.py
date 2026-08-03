import os
import shlex
import subprocess
import tempfile

from pyfr.cache import ObjectCache
from pyfr.nputil import npdtype_to_ctypestype
from pyfr.util import digest


class MCCCompiler:
    def __init__(self):
        self.mcc = os.environ.get('PYFR_MCC_PATH', 'mcc')

    def compile(self, name, src, flags=[]):
        with tempfile.TemporaryDirectory() as tmpdir:
            src_path = os.path.join(tmpdir, f'{name}.mu')
            out_path = os.path.join(tmpdir, f'{name}.o')

            with open(src_path, 'w') as f:
                f.write(src)

            cmd = [self.mcc, '--musa-device-only', '-c', src_path, '-o',
                   out_path]
            cmd += flags

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode != 0:
                raise RuntimeError(result.stderr)

            with open(out_path, 'rb') as f:
                return f.read()


class MUSACompiler:
    def __init__(self, musa):
        from ctypes import c_int

        self.mcc = MCCCompiler()
        self.cache = ObjectCache('musa')

        version = c_int()
        musa.lib.muDriverGetVersion(version)
        self.version = version.value

    def build(self, name, src, flags=[]):
        ckey = digest(self.version, name, src, flags)

        code = self.cache.get_bytes(ckey)
        if code is None:
            code = self.mcc.compile(name, src, flags)

            self.cache.set_with_bytes(ckey, code)

        return code


class MUSACompilerModule:
    def __init__(self, backend, src):
        with backend.region('compile'):
            src = f'extern "C"\n{{\n{src}\n}}'

            cmajor, cminor = backend.musa.compute_capability()

            flags = [
                f'--offload-arch=mp_{cmajor}{cminor}',
            ]

            cflags = backend.cfg.get('backend-musa', 'cflags', '')
            flags += shlex.split(cflags)

            code = backend.compiler.build('kernel', src, flags)

            self.mod = backend.musa.load_module(code)

    def get_function(self, name, argtypes):
        argtypes = [npdtype_to_ctypestype(arg) for arg in argtypes]

        return self.mod.get_function(name, argtypes)
