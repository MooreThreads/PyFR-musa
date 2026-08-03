from math import prod

from pyfr.backends.base.generator import BaseGPUKernelGenerator


class MUSAKernelGenerator(BaseGPUKernelGenerator):
    _lid = ('threadIdx.x', 'threadIdx.y')
    _gid = 'ixdtype_t(blockIdx.x)*blockDim.x + threadIdx.x'
    _shared_prfx = '__shared__'
    _shared_sync = '__syncthreads()'

    def _render_spec(self):
        res = '__restrict__'

        kargs = [f'ixdtype_t {d}' for d in self._dims]

        kargs.extend(f'{sa.dtype} {sa.name}' for sa in self.scalargs)

        for va in self.vectargs:
            if va.intent == 'in':
                kargs.append(f'const {va.dtype}* {res} {va.name}_v')
            else:
                kargs.append(f'{va.dtype}* {res} {va.name}_v')

            if va.isview:
                kargs.append(f'const ixdtype_t* {res} {va.name}_vix')

                if self.ndim == 2 and not va.isbroadcastc:
                    kargs.append(f'ixdtype_t {va.name}_vrstri')
                elif va.ncdim == 2:
                    kargs.append(f'const ixdtype_t* {res} {va.name}_vrstri')
            elif self.needs_ldim(va):
                kargs.append(f'ixdtype_t ld{va.name}')

        nthrds = prod(self.block1d if self.ndim == 1 else self.block2d)
        kattrs = f'__global__ __launch_bounds__({nthrds})'

        return '{0} void {1}({2})'.format(kattrs, self.name, ', '.join(kargs))
