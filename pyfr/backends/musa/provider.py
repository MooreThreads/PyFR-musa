from weakref import WeakKeyDictionary

from pyfr.backends.base import (BaseKernelProvider, BaseOrderedMetaKernel,
                                BasePointwiseKernelProvider,
                                BaseUnorderedMetaKernel, Kernel)
from pyfr.backends.musa.compiler import MUSACompilerModule
from pyfr.backends.musa.driver import MUSAErrorNotSupported
from pyfr.backends.musa.generator import MUSAKernelGenerator
from pyfr.cache import memoize


def get_grid_for_block(block, nrow, ncol=1):
    return (-(-nrow // block[0]), -(-ncol // block[1]), 1)


class MUSAKernel(Kernel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if hasattr(self, 'bind') and hasattr(self, 'add_to_graph'):
            self.gnodes = WeakKeyDictionary()


class MUSAOrderedMetaKernel(BaseOrderedMetaKernel):
    def add_to_graph(self, graph, dnodes):
        for k in self.kernels:
            dnodes = [k.add_to_graph(graph, dnodes)]

        return dnodes[0]


class MUSAUnorderedMetaKernel(BaseUnorderedMetaKernel):
    def add_to_graph(self, graph, dnodes):
        nodes = [k.add_to_graph(graph, dnodes) for k in self.kernels]

        return graph.graph.add_empty(nodes)


class MUSAKernelProvider(BaseKernelProvider):
    @memoize
    def _build_kernel(self, name, src, argtypes, argn=[]):
        mod = MUSACompilerModule(self.backend, src)
        return mod.get_function(name, argtypes)

    def _benchmark(self, kfunc, nbench=4, nwarmup=1):
        try:
            stream = self._bench_stream
            start_evt = self._bench_start_evt
            stop_evt = self._bench_stop_evt
        except AttributeError:
            musa = self.backend.musa
            self._bench_stream = stream = musa.create_stream()
            self._bench_start_evt = start_evt = musa.create_event(timing=True)
            self._bench_stop_evt = stop_evt = musa.create_event(timing=True)

        for i in range(nbench + nwarmup):
            if i == nwarmup:
                start_evt.record(stream)

            kfunc(stream)

        stop_evt.record(stream)
        stream.synchronize()

        return stop_evt.elapsed_time(start_evt) / nbench


class MUSAPointwiseKernelProvider(MUSAKernelProvider,
                                  BasePointwiseKernelProvider):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._block1d = (64, 1, 1)
        self._block2d = (32, 8, 1)

        class KernelGenerator(MUSAKernelGenerator):
            block1d = self._block1d
            block2d = self._block2d

        self.kernel_generator_cls = KernelGenerator

    def _instantiate_kernel(self, dims, fun, arglst, argm, argv):
        rtargs = []
        block = self._block1d if len(dims) == 1 else self._block2d
        grid = get_grid_for_block(block, dims[-1])

        try:
            fun.set_shared_size(carveout=25 if fun.shared_mem else 0)
        except MUSAErrorNotSupported:
            pass

        params = fun.make_params(grid, block)

        for i, k in enumerate(arglst):
            if isinstance(k, str):
                rtargs.append((i, k))
            else:
                params.set_arg(i, k)

        class PointwiseKernel(MUSAKernel):
            if rtargs:
                rtnames = tuple(k for _, k in rtargs)

                def bind(self, **kwargs):
                    for i, k in rtargs:
                        if k in kwargs:
                            params.set_arg(i, kwargs[k])

                    for graph, gnode in self.gnodes.items():
                        graph.stale_kparams[gnode] = params

            def add_to_graph(self, graph, deps):
                gnode = graph.graph.add_kernel(params, deps)

                if rtargs:
                    self.gnodes[graph] = gnode

                return gnode

            def run(self, stream):
                fun.exec_async(stream, params)

        return PointwiseKernel(argm, argv)
