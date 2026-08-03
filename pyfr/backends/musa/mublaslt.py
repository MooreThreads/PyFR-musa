from collections import namedtuple
import ctypes
from ctypes import (POINTER, Structure, byref, c_double, c_float, c_int,
                    c_int64, c_size_t, c_uint64, c_void_p, sizeof)

import numpy as np

from pyfr.backends.base import NotSuitableError
from pyfr.backends.musa.provider import MUSAKernel, MUSAKernelProvider
from pyfr.ctypesutil import LibWrapper, load_library


class MUBLASLtError(Exception): pass
class MUBLASLtNotInitialized(MUBLASLtError): pass
class MUBLASLtAllocFailed(MUBLASLtError): pass
class MUBLASLtInvalidValue(MUBLASLtError): pass
class MUBLASLtArchMismatch(MUBLASLtError): pass
class MUBLASLtMappingError(MUBLASLtError): pass
class MUBLASLtExecutionFailed(MUBLASLtError): pass
class MUBLASLtInternalError(MUBLASLtError): pass
class MUBLASLtStatusNotSupported(MUBLASLtError): pass


class MUBLASLtMatmulAlgo(Structure):
    _fields_ = [('data', c_uint64 * 8)]


class MUBLASLtMatmulHeuristicResult(Structure):
    _fields_ = [
        ('algo', MUBLASLtMatmulAlgo),
        ('workspace_size', c_size_t),
        ('state', c_int),
        ('waves_count', c_float),
        ('reserved', c_int * 4),
    ]


class MUBLASLtWrappers(LibWrapper):
    _libname = 'mublasLt'

    def _load_library(self):
        load_library('musart', ctypes.RTLD_GLOBAL)
        load_library('musa', ctypes.RTLD_GLOBAL)
        load_library('mublas', ctypes.RTLD_GLOBAL)
        return load_library(self._libname, self._mode)

    _statuses = {
        0x1: MUBLASLtNotInitialized,
        0x2: MUBLASLtAllocFailed,
        0x3: MUBLASLtInvalidValue,
        0x4: MUBLASLtArchMismatch,
        0x5: MUBLASLtMappingError,
        0x6: MUBLASLtExecutionFailed,
        0x7: MUBLASLtInternalError,
        0x8: MUBLASLtStatusNotSupported,
        '*': MUBLASLtError
    }

    COMPUTE_32F = 68
    COMPUTE_64F = 70
    MATMUL_DESC_TRANSA = (c_int, 3)
    MATMUL_DESC_TRANSB = (c_int, 4)
    MATMUL_DESC_TRANSC = (c_int, 5)
    MATMUL_PREF_MAX_WORKSPACE_BYTES = (c_size_t, 1)
    OP_N = 0
    OP_T = 1
    R_32F = 0
    R_64F = 1

    _functions = [
        (c_int, 'mublasLtCreate', POINTER(c_void_p)),
        (c_int, 'mublasLtDestroy', c_void_p),
        (c_int, 'mublasLtMatmul', c_void_p, c_void_p, c_void_p, c_void_p,
         c_void_p, c_void_p, c_void_p, c_void_p, c_void_p, c_void_p, c_void_p,
         c_void_p, POINTER(MUBLASLtMatmulAlgo), c_void_p, c_size_t, c_void_p),
        (c_int, 'mublasLtMatmulAlgoGetHeuristic', c_void_p, c_void_p, c_void_p,
         c_void_p, c_void_p, c_void_p, c_void_p, c_int,
         POINTER(MUBLASLtMatmulHeuristicResult), POINTER(c_int)),
        (c_int, 'mublasLtMatmulDescCreate', POINTER(c_void_p), c_int, c_int),
        (c_int, 'mublasLtMatmulDescDestroy', c_void_p),
        (c_int, 'mublasLtMatmulDescSetAttribute', c_void_p, c_int, c_void_p,
         c_size_t),
        (c_int, 'mublasLtMatrixLayoutCreate', POINTER(c_void_p), c_int,
         c_uint64, c_uint64, c_int64),
        (c_int, 'mublasLtMatrixLayoutDestroy', c_void_p),
        (c_int, 'mublasLtMatmulPreferenceCreate', POINTER(c_void_p)),
        (c_int, 'mublasLtMatmulPreferenceDestroy', c_void_p),
        (c_int, 'mublasLtMatmulPreferenceSetAttribute', c_void_p, c_int,
         c_void_p, c_size_t),
    ]


class _MUBLASLtBase:
    _fn_prefix = None

    def __init__(self, mublaslt, ptr, attrs=[]):
        self.mublaslt = mublaslt
        self._as_parameter_ = ptr.value

        for (ctype, k), v in attrs:
            setter = getattr(mublaslt.lib, f'{self._fn_prefix}SetAttribute')
            setter(self, k, byref(ctype(v)), sizeof(ctype))

    def __del__(self):
        try:
            getattr(self.mublaslt.lib, f'{self._fn_prefix}Destroy')(self)
        except AttributeError:
            pass


class MUBLASLtMatmulDesc(_MUBLASLtBase):
    _fn_prefix = 'mublasLtMatmulDesc'

    def __init__(self, mublaslt, ctype, dtype, attrs=[]):
        ptr = c_void_p()
        getattr(mublaslt.lib, f'{self._fn_prefix}Create')(ptr, ctype, dtype)

        super().__init__(mublaslt, ptr, attrs)


class MUBLASLtMatmulPreference(_MUBLASLtBase):
    _fn_prefix = 'mublasLtMatmulPreference'

    def __init__(self, mublaslt, attrs=[]):
        ptr = c_void_p()
        getattr(mublaslt.lib, f'{self._fn_prefix}Create')(ptr)

        super().__init__(mublaslt, ptr, attrs)


class MUBLASLtMatrixLayout(_MUBLASLtBase):
    _fn_prefix = 'mublasLtMatrixLayout'

    def __init__(self, mublaslt, mat, dtype):
        ptr = c_void_p()

        getattr(mublaslt.lib, f'{self._fn_prefix}Create')(
            ptr, dtype, mat.ncol, mat.nrow, mat.leaddim
        )

        super().__init__(mublaslt, ptr)


GEMMDesc = namedtuple('GEMMDesc', ['mm', 'a', 'b', 'c', 'algo', 'ws_size'])


class MUSAMUBLASLtKernels(MUSAKernelProvider):
    WORKSPACE_MAX_SIZE = 32*1024**2

    def __init__(self, backend):
        super().__init__(backend)

        self.handle = c_void_p()

        self.lib = MUBLASLtWrappers()

        self.lib.mublasLtCreate(self.handle)

        self.nkerns = backend.cfg.getint('backend-musa', 'mublas-nkerns', 512)

        self._mul_cache = {}

    def __del__(self):
        if self.handle:
            self.lib.mublasLtDestroy(self.handle)

    def mul(self, a, b, out, alpha=1.0, beta=0.0):
        musa = self.backend.musa
        w, h = self.lib, self.handle

        if a.nrow != out.nrow or a.ncol != b.nrow or b.ncol != out.ncol:
            raise ValueError('Incompatible matrices for out = a*b')

        m, n, k = b.ncol, a.nrow, a.ncol
        A, B, C = b, a, out

        ckey = (A.dtype, alpha, beta, m, n, k, A.leaddim, B.leaddim, C.leaddim)

        if a.dtype == np.float64:
            alpha_ct, beta_ct = c_double(alpha), c_double(beta)
            ctype = w.COMPUTE_64F
            dtype = w.R_64F
        else:
            alpha_ct, beta_ct = c_float(alpha), c_float(beta)
            ctype = w.COMPUTE_32F
            dtype = w.R_32F

        def gemm(stream):
            w.mublasLtMatmul(
                h, desc.mm, byref(alpha_ct), A, desc.a, B,
                desc.b, byref(beta_ct), C, desc.c, C, desc.c,
                byref(desc.algo), ws_ptr, desc.ws_size, stream
            )

        try:
            desc, dt = self._mul_cache[ckey]
        except KeyError:
            ifac = self.backend.autotune_ifac

            a_desc = MUBLASLtMatrixLayout(self, A, dtype)
            b_desc = MUBLASLtMatrixLayout(self, B, dtype)
            c_desc = MUBLASLtMatrixLayout(self, C, dtype)

            mm_attrs = [(w.MATMUL_DESC_TRANSA, w.OP_N),
                        (w.MATMUL_DESC_TRANSB, w.OP_N),
                        (w.MATMUL_DESC_TRANSC, w.OP_N)]
            mm_desc = MUBLASLtMatmulDesc(self, ctype, dtype, attrs=mm_attrs)

            ws_ptr = musa.mem_alloc(self.WORKSPACE_MAX_SIZE)

            pref_attrs = [(w.MATMUL_PREF_MAX_WORKSPACE_BYTES, ws_ptr.nbytes)]
            pref = MUBLASLtMatmulPreference(self, attrs=pref_attrs)

            heurs = (MUBLASLtMatmulHeuristicResult * self.nkerns)()
            nreturn = c_int()
            w.mublasLtMatmulAlgoGetHeuristic(
                h, mm_desc, a_desc, b_desc, c_desc, c_desc, pref,
                self.nkerns, heurs, byref(nreturn)
            )

            out_np = getattr(out, 'parent', out).get()

            best_kern = None
            try:
                for heur in heurs[:nreturn.value]:
                    desc = GEMMDesc(
                        mm_desc, a_desc, b_desc, c_desc, heur.algo,
                        heur.workspace_size
                    )

                    try:
                        dt = self._benchmark(gemm)
                    except (MUBLASLtAllocFailed,
                            MUBLASLtInvalidValue,
                            MUBLASLtStatusNotSupported,
                            MUBLASLtMappingError):
                        continue

                    if best_kern is None or dt < ifac*best_kern[-1]:
                        best_kern = desc, dt
            finally:
                getattr(out, 'parent', out).set(out_np)

            if best_kern is None:
                raise NotSuitableError(
                    'No suitable MUBLASLt algorithm found'
                )

            self._mul_cache[ckey] = desc, dt = best_kern

        ws_ptr = musa.mem_alloc(desc.ws_size) if desc.ws_size else None

        class MulKernel(MUSAKernel):
            def add_to_graph(self, graph, deps):
                stream = musa.create_stream()

                stream.begin_capture()
                gemm(stream)
                gnode = stream.end_capture()

                return graph.graph.add_graph(gnode, deps)

            def run(self, stream):
                gemm(stream)

        return MulKernel(mats=[a, b, out], dt=dt, misc=[ws_ptr])
