import numpy as np

from pyfr.backends.base import NullKernel
from pyfr.backends.musa.provider import (MUSAKernel, MUSAKernelProvider,
                                         get_grid_for_block)


class MUSAPackingKernels(MUSAKernelProvider):
    def _extract_args(self, xmv):
        if isinstance(xmv, self.backend.xchg_view_cls):
            return xmv.xchgmat, xmv.view
        else:
            return xmv, None

    def _packing_kern(self, type, v, xm):
        src = self.backend.lookup.get_template('packing').render()

        kern = self._build_kernel(f'{type}_view', src,
                                  [self.backend.ixdtype]*3 + [np.uintp]*4)

        block = (128, 1, 1)
        grid = get_grid_for_block(block, v.n)

        params = kern.make_params(grid, block)
        params.set_args(v.n, v.nvrow, v.nvcol, v.basedata, v.mapping,
                        v.rstrides or 0, xm)

        return kern, params

    def pack(self, xmv):
        musa = self.backend.musa
        xm, v = self._extract_args(xmv)

        if v:
            kern, params = self._packing_kern('pack', v, xm)

        if xm.elide_copy:
            if v:
                class PackKernel(MUSAKernel):
                    def add_to_graph(self, graph, deps):
                        return graph.graph.add_kernel(params, deps)

                    def run(self, stream):
                        kern.exec_async(stream, params)
            else:
                return NullKernel()
        else:
            class PackKernel(MUSAKernel):
                def add_to_graph(self, graph, deps):
                    if v:
                        deps = [graph.graph.add_kernel(params, deps)]

                    return graph.graph.add_memcpy(xm.hdata, xm.data, xm.nbytes,
                                                  deps)

                def run(self, stream):
                    if v:
                        kern.exec_async(stream, params)

                    musa.memcpy(xm.hdata, xm.data, xm.nbytes, stream)

        return PackKernel(mats=[xmv])

    def unpack(self, xmv):
        musa = self.backend.musa
        xm, v = self._extract_args(xmv)

        if v:
            kern, params = self._packing_kern('unpack', v, xm)

        if xm.elide_copy:
            if v:
                class UnpackKernel(MUSAKernel):
                    def add_to_graph(self, graph, deps):
                        return graph.graph.add_kernel(params, deps)

                    def run(self, stream):
                        kern.exec_async(stream, params)
            else:
                return NullKernel()
        else:
            class UnpackKernel(MUSAKernel):
                def add_to_graph(self, graph, deps):
                    gcopy = graph.graph.add_memcpy(xm.data, xm.hdata,
                                                   xm.nbytes, deps)

                    if v:
                        return graph.graph.add_kernel(params, [gcopy])
                    else:
                        return gcopy

                def run(self, stream):
                    musa.memcpy(xm.data, xm.hdata, xm.nbytes, stream)

                    if v:
                        kern.exec_async(stream, params)

        return UnpackKernel(mats=[xmv])
