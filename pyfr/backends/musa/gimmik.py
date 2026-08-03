import pkgutil
import re
from weakref import finalize

from gimmik.base import MatMul
from mako.lookup import TemplateLookup
from mako.template import Template
import numpy as np

from pyfr.backends.base import NotSuitableError
from pyfr.backends.musa.provider import MUSAKernel, MUSAKernelProvider


class _MUSATemplateLookup(TemplateLookup):
    def adjust_uri(self, uri, relto):
        return uri

    def get_template(self, name):
        src = pkgutil.get_data(
            'pyfr.backends.musa.kernels.gimmik', f'{name}.mako'
        )
        return Template(src, lookup=self)


class MUSAMatMul(MatMul):
    platform = 'musa'
    basemeta = {'block': (128, 1, 1), 'width': 1, 'shared': 0,
                'dynamic_shared': 0}

    def _kernel_generators(self, dtype, dsize, *, compute_capability=None):
        yield ('cstream', {}, {})
        yield ('bstream', {}, {})

        ms, bsz, blkx = 4, 24, 32
        args = {'msplit': ms, 'bsz': bsz, 'blockx': blkx}
        meta = {'block': (blkx, ms, 1), 'shared': 2*bsz*blkx*dsize}
        yield ('bstream-msplit', args, meta)

        ks, csz, blkx = 2, 24, 32
        args = {'ksplit': ks, 'csz': csz, 'blockx': blkx}
        meta = {'block': (blkx, ks, 1),
                'shared': (ks - 1)*csz*blkx*dsize}
        yield ('cstream-ksplit', args, meta)

        if (dtype == 'float' and self.aligne is not None and
                self.aligne % 2 == 0):
            args = {'dtype': 'float2', 'width': 2}
            meta = {'width': 2}
            yield ('cstream', args, meta)

            ms, bsz, blkx = 4, 16, 32
            args = {'dtype': 'float2', 'width': 2, 'msplit': ms,
                    'bsz': bsz, 'blockx': blkx}
            meta = {'block': (blkx, ms, 1), 'width': 2,
                    'shared': 2*blkx*bsz*2*dsize}
            yield ('bstream-msplit', args, meta)

            ks, csz, blkx = 2, 24, 32
            args = {'dtype': 'float2', 'width': 2, 'ksplit': ks,
                    'csz': csz, 'blockx': blkx}
            meta = {'block': (blkx, ks, 1), 'width': 2,
                    'shared': 2*(ks - 1)*csz*blkx*dsize}
            yield ('cstream-ksplit', args, meta)

    def _process_meta(self, meta):
        if self.n is not None:
            div = meta['block'][0]*meta['width']
            meta['grid'] = (-(-self.n // div), 1, 1)

    def _render_kernel(self, dtype, tplname, tplargs):
        tpl = _MUSATemplateLookup().get_template(tplname)
        src = tpl.render(**tplargs)

        if dtype == 'float':
            src = re.sub(r'(?=\d*[.eE])(?=\.?\d)\d*\.?\d*(?:[eE][+-]?\d+)?',
                         r'\g<0>f', src)

        src = re.sub(r'^\w+\n$', '', src.strip())
        src = re.sub(r'\n\n+', r'\n\n', src) + '\n'
        return re.sub(r'\w+$', '', src)


class MUSAGiMMiKKernels(MUSAKernelProvider):
    def __init__(self, backend):
        super().__init__(backend)

        self.nkerns = backend.cfg.getint('backend-musa', 'gimmik-nkerns', 8)

        self.nbench = backend.cfg.getint('backend-musa', 'gimmik-nbench', 5)

        self._mul_kerns = {}

    def mul(self, a, b, out, alpha=1.0, beta=0.0):
        if a.nrow != out.nrow or a.ncol != b.nrow or b.ncol != out.ncol:
            raise ValueError('Incompatible matrices for out = a*b')

        if 'const' not in a.tags:
            raise NotSuitableError('GiMMiK requires a constant a matrix')

        arr = a.get()
        nnz, nuq = np.count_nonzero(arr), len(np.unique(np.abs(arr)))

        if nuq > 28 and nnz / arr.size > 0.15:
            raise NotSuitableError('Matrix is inappropriate for GiMMiK')

        ldb, ldc = b.leaddim, out.leaddim

        if 'align' in b.tags and 'align' in out.tags:
            aligne = self.backend.alignb // b.itemsize
        else:
            aligne = None

        ckey = (a.mid, alpha, beta, aligne, ldb, ldc)

        try:
            kern, grid, block, dt = self._mul_kerns[ckey]
        except KeyError:
            ifac = self.backend.autotune_ifac
            kname = f'gimmik_mm_{arr.shape[0]}x{arr.shape[1]}'
            kdata = None
            best_kern = None

            out_np = getattr(out, 'parent', out).get()

            mm = MUSAMatMul(alpha*arr, beta=beta, aligne=aligne, n=b.ncol,
                            ldb=ldb, ldc=ldc)
            kgen = mm.kernels(
                a.dtype, kname=kname,
                compute_capability=self.backend.musa.compute_capability()
            )

            try:
                for i in range(self.nkerns):
                    src, meta = kgen.send(kdata)
                    kern = self._build_kernel(kname, src, 'PP')

                    if kern.local_mem and not kern.shared_mem:
                        kern.set_shared_size(carveout=0)

                    params = kern.make_params(meta['grid'], meta['block'])
                    params.set_args(b, out)

                    dt = self._benchmark(
                        lambda stream: kern.exec_async(stream, params),
                        nbench=self.nbench
                    )

                    if best_kern is None or dt < ifac*best_kern[-1]:
                        best_kern = kern, meta['grid'], meta['block'], dt

                    kdata = {
                        'runtime': dt,
                        'registers': kern.nreg,
                        'local_mem': kern.local_mem,
                        'shared_mem': kern.shared_mem
                    }
            except StopIteration:
                pass

            getattr(out, 'parent', out).set(out_np)

            self._mul_kerns[ckey] = kern, grid, block, dt = best_kern
            finalize(a, lambda: self._mul_kerns.pop(ckey))

        params = kern.make_params(grid, block)
        params.set_args(b, out)

        class MulKernel(MUSAKernel):
            def add_to_graph(self, graph, deps):
                return graph.graph.add_kernel(params, deps)

            def run(self, stream):
                kern.exec_async(stream, params)

        return MulKernel(mats=[a, b, out], dt=dt)
