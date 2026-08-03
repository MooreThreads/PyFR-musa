import ast
import inspect
from pathlib import Path
import unittest

import numpy as np

from pyfr.backends.base import Graph
from pyfr.backends.cuda import CUDABackend
from pyfr.backends.musa import MUSABackend
from pyfr.backends.musa.driver import MUSAErrorNotSupported, MUSAWrappers
from pyfr.backends.musa.gimmik import MUSAMatMul
from pyfr.backends.musa.types import MUSAGraph
from pyfr.backends.openmp import OpenMPBackend


class _Config:
    def getbool(self, section, option, default=False):
        return default


class _NativeGraph:
    pass


class _MUSA:
    def __init__(self):
        self.graph = _NativeGraph()

    def create_graph(self):
        return self.graph


class _Backend:
    cfg = _Config()

    def __init__(self):
        self.musa = _MUSA()


class MUSABackendIdentityTests(unittest.TestCase):
    def test_backend_has_independent_identity(self):
        self.assertEqual(MUSABackend.name, 'musa')
        self.assertFalse(issubclass(MUSABackend, CUDABackend))
        self.assertFalse(issubclass(MUSABackend, OpenMPBackend))

    def test_sources_do_not_import_cuda_or_openmp(self):
        root = Path(inspect.getfile(MUSABackend)).parent
        forbidden_modules = {'pyfr.backends.cuda', 'pyfr.backends.openmp'}

        for path in root.glob('*.py'):
            tree = ast.parse(path.read_text(), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    modules = {alias.name for alias in node.names}
                elif isinstance(node, ast.ImportFrom):
                    modules = {node.module or ''}
                else:
                    continue

                self.assertTrue(
                    forbidden_modules.isdisjoint(modules),
                    f'{path} imports a fallback backend: {modules}'
                )

            source = path.read_text()
            self.assertNotIn('CUDAMatMul', source)
            self.assertNotIn('--cuda-gpu-arch', source)

    def test_graph_uses_native_musa_graph(self):
        backend = _Backend()
        graph = MUSAGraph(backend)

        self.assertIsInstance(graph, Graph)
        self.assertIs(graph.graph, backend.musa.graph)
        self.assertEqual(graph.stale_kparams, {})

    def test_only_not_supported_carveout_error_is_mapped(self):
        self.assertIs(MUSAWrappers._statuses[801], MUSAErrorNotSupported)

    def test_gimmik_templates_are_musa_compilable(self):
        mat = np.array([[1.0, 0.0], [0.5, -1.0]])
        kernels = MUSAMatMul(mat, n=32, ldb=32, ldc=32).kernels(
            np.float64, kname='musa_identity', compute_capability=(3, 1)
        )

        forbidden_intrinsics = {'__barrier_sync', '__ldcg', '__stcg'}
        for _ in range(4):
            source, _ = kernels.send(None)
            for intrinsic in forbidden_intrinsics:
                self.assertNotIn(intrinsic, source)


if __name__ == '__main__':
    unittest.main()
