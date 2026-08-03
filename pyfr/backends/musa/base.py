import re

import numpy as np

from pyfr.backends.base import BaseBackend
from pyfr.mpiutil import get_local_rank


class MUSABackend(BaseBackend):
    name = 'musa'
    blocks = False

    def __init__(self, cfg):
        super().__init__(cfg)

        from pyfr.backends.musa.compiler import MUSACompiler
        from pyfr.backends.musa.driver import MUSA, MUSAError

        self.musa = MUSA()

        devid = cfg.get('backend-musa', 'device-id', 'local-rank')

        uuid = '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
        if not re.match(rf'(round-robin|local-rank|\d+|{uuid})$', devid):
            raise ValueError('Invalid device-id')

        if devid == 'round-robin':
            for i in range(self.musa.device_count()):
                try:
                    self.musa.set_device(i)
                    break
                except MUSAError:
                    pass
            else:
                raise RuntimeError('Unable to create a MUSA context')
        elif devid == 'local-rank':
            self.musa.set_device(get_local_rank())
        elif '-' in devid:
            for i in range(self.musa.device_count()):
                if str(self.musa.device_uuid(i)) == devid:
                    self.musa.set_device(i)
                    break
            else:
                raise RuntimeError(f'Unable to find MUSA device {devid}')
        else:
            self.musa.set_device(int(devid))

        self.compiler = MUSACompiler(self.musa)

        self.alignb = 128

        self.soasz = 32
        self.csubsz = self.soasz

        self.mpitype = cfg.get('backend-musa', 'mpi-type', 'standard')
        if self.mpitype not in {'standard', 'musa-aware'}:
            raise ValueError('Invalid MUSA backend MPI type')

        from pyfr.backends.musa import (blasext, mublaslt, gimmik, packing,
                                        provider, types)

        self.const_matrix_cls = types.MUSAConstMatrix
        self.graph_cls = types.MUSAGraph
        self.matrix_cls = types.MUSAMatrix
        self.matrix_slice_cls = types.MUSAMatrixSlice
        self.view_cls = types.MUSAView
        self.xchg_matrix_cls = types.MUSAXchgMatrix
        self.xchg_view_cls = types.MUSAXchgView
        self.ordered_meta_kernel_cls = provider.MUSAOrderedMetaKernel
        self.unordered_meta_kernel_cls = provider.MUSAUnorderedMetaKernel

        kprovs = [provider.MUSAPointwiseKernelProvider,
                  blasext.MUSABlasExtKernels,
                  packing.MUSAPackingKernels,
                  gimmik.MUSAGiMMiKKernels,
                  mublaslt.MUSAMUBLASLtKernels]
        self._providers = [k(self) for k in kprovs]

        self.pointwise = self._providers[0]

        self._stream = self.musa.create_stream()

        self._xfer_buf = None

    def xfer_buf(self, shape, dtype):
        nbytes = np.prod(shape)*np.dtype(dtype).itemsize

        if self._xfer_buf is None or self._xfer_buf.nbytes < nbytes:
            self._xfer_buf = self.musa.pagelocked_empty((nbytes,), np.uint8)

        return self._xfer_buf[:nbytes].view(dtype).reshape(shape)

    @property
    def platform_id(self):
        return self.musa.device_name()

    def run_kernels(self, kernels, wait=False):
        for k in kernels:
            k.run(self._stream)

        if wait:
            self._stream.synchronize()

    def run_graph(self, graph, wait=False):
        graph.run(self._stream)

        if wait:
            self._stream.synchronize()

    def wait(self):
        self._stream.synchronize()

    def memory_info(self):
        mi = super().memory_info()
        free, total = self.musa.mem_info()
        return mi._replace(free=free, total=total)

    def _malloc_impl(self, nbytes):
        data = self.musa.mem_alloc(nbytes)

        self.musa.memset(data, 0, nbytes)

        return data
