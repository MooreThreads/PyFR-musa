import ast
import inspect
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

from pyfr.backends.base import Graph
from pyfr.backends.base import NotSuitableError
from pyfr.backends.cuda import CUDABackend
from pyfr.backends.musa import MUSABackend
from pyfr.backends.musa.driver import MUSAErrorNotSupported, MUSAWrappers
from pyfr.backends.musa.gimmik import MUSAMatMul
from pyfr.backends.musa.mublaslt import (MUBLASLtAllocFailed,
                                         MUBLASLtArchMismatch,
                                         MUBLASLtError,
                                         MUBLASLtExecutionFailed,
                                         MUBLASLtInternalError,
                                         MUBLASLtInvalidValue,
                                         MUBLASLtMappingError,
                                         MUBLASLtNotInitialized,
                                         MUBLASLtStatusNotSupported,
                                         MUBLASLtWrappers,
                                         MUSAMUBLASLtKernels)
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


class _Workspace:
    nbytes = MUSAMUBLASLtKernels.WORKSPACE_MAX_SIZE


class _AutotuneMUSA(_MUSA):
    def mem_alloc(self, nbytes):
        workspace = _Workspace()
        workspace.nbytes = nbytes
        return workspace


class _AutotuneBackend:
    autotune_ifac = 1.0

    def __init__(self):
        self.musa = _AutotuneMUSA()


class _Matrix:
    dtype = np.dtype(np.float64)
    nrow = ncol = leaddim = 2

    def __init__(self):
        self.values = np.array([17.0])
        self.restored = []

    def get(self):
        return self.values.copy()

    def set(self, values):
        self.values = values.copy()
        self.restored.append(values.copy())


class _Descriptor:
    def __init__(self, *args, **kwargs):
        pass


class _ControlledMUBLASLt:
    COMPUTE_64F = 70
    R_64F = 1
    MATMUL_DESC_TRANSA = (int, 3)
    MATMUL_DESC_TRANSB = (int, 4)
    MATMUL_DESC_TRANSC = (int, 5)
    MATMUL_PREF_MAX_WORKSPACE_BYTES = (int, 1)
    OP_N = 0

    def __init__(self, failures=()):
        self.failures = dict(failures)
        self.calls = []
        self.out = None

    def mublasLtMatmulAlgoGetHeuristic(self, *args):
        heurs, nreturn = args[-2:]
        for i in range(2):
            heurs[i].algo.data[0] = i
            heurs[i].workspace_size = i
        nreturn._obj.value = 2

    def mublasLtMatmul(self, *args):
        algo = args[-4]._obj.data[0]
        self.calls.append(algo)
        self.out.values[:] = -algo - 1
        failure = self.failures.get(algo)
        if failure:
            raise failure


def _controlled_provider(failures=()):
    provider = MUSAMUBLASLtKernels.__new__(MUSAMUBLASLtKernels)
    provider.backend = _AutotuneBackend()
    provider.handle = None
    provider.lib = lib = _ControlledMUBLASLt(failures)
    provider.nkerns = 2
    provider._mul_cache = {}
    provider._benchmark = lambda gemm: (gemm(object()), 1.0)[1]
    return provider, lib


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


class MUSAMUBLASLtAutotuneTests(unittest.TestCase):
    descriptors = patch.multiple(
        'pyfr.backends.musa.mublaslt',
        MUBLASLtMatrixLayout=_Descriptor,
        MUBLASLtMatmulDesc=_Descriptor,
        MUBLASLtMatmulPreference=_Descriptor,
    )

    def test_statuses_match_musa_52_vendor_values(self):
        self.assertEqual(MUBLASLtWrappers._statuses, {
            1: MUBLASLtNotInitialized,
            2: MUBLASLtAllocFailed,
            3: MUBLASLtInvalidValue,
            4: MUBLASLtArchMismatch,
            5: MUBLASLtMappingError,
            6: MUBLASLtExecutionFailed,
            7: MUBLASLtInternalError,
            8: MUBLASLtStatusNotSupported,
            '*': MUBLASLtError,
        })

    @descriptors
    def test_allocation_failed_candidate_is_skipped_and_output_restored(self):
        provider, lib = _controlled_provider({0: MUBLASLtAllocFailed})
        a, b, out = _Matrix(), _Matrix(), _Matrix()
        lib.out = out

        provider.mul(a, b, out)

        self.assertEqual(lib.calls, [0, 1])
        self.assertEqual(provider._mul_cache.popitem()[1][0].algo.data[0], 1)
        np.testing.assert_array_equal(out.values, [17.0])
        self.assertEqual(len(out.restored), 1)

    @descriptors
    def test_demonstrated_invalid_candidate_is_skipped(self):
        provider, lib = _controlled_provider({0: MUBLASLtInvalidValue})
        a, b, out = _Matrix(), _Matrix(), _Matrix()
        lib.out = out

        provider.mul(a, b, out)

        self.assertEqual(lib.calls, [0, 1])
        self.assertEqual(provider._mul_cache.popitem()[1][0].algo.data[0], 1)

    @descriptors
    def test_all_failed_candidates_raise_and_restore_output(self):
        provider, lib = _controlled_provider({
            0: MUBLASLtAllocFailed,
            1: MUBLASLtAllocFailed,
        })
        a, b, out = _Matrix(), _Matrix(), _Matrix()
        lib.out = out

        with self.assertRaisesRegex(NotSuitableError, 'No suitable'):
            provider.mul(a, b, out)

        self.assertEqual(lib.calls, [0, 1])
        np.testing.assert_array_equal(out.values, [17.0])
        self.assertFalse(provider._mul_cache)

    @descriptors
    def test_cached_execution_allocation_failure_is_visible(self):
        provider, lib = _controlled_provider()
        a, b, out = _Matrix(), _Matrix(), _Matrix()
        lib.out = out
        kernel = provider.mul(a, b, out)
        selected = provider._mul_cache.popitem()[1][0].algo.data[0]
        lib.failures[selected] = MUBLASLtAllocFailed

        with self.assertRaises(MUBLASLtAllocFailed):
            kernel.run(object())

    @descriptors
    def test_execution_failure_during_autotune_is_visible_and_restores(self):
        provider, lib = _controlled_provider({0: MUBLASLtExecutionFailed})
        a, b, out = _Matrix(), _Matrix(), _Matrix()
        lib.out = out

        with self.assertRaises(MUBLASLtExecutionFailed):
            provider.mul(a, b, out)

        self.assertEqual(lib.calls, [0])
        np.testing.assert_array_equal(out.values, [17.0])
        self.assertFalse(provider._mul_cache)


if __name__ == '__main__':
    unittest.main()
