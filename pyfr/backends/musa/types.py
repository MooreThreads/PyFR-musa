from functools import cached_property

import numpy as np

import pyfr.backends.base as base


class _MUSAMatrixCommon:
    @cached_property
    def _as_parameter_(self):
        return self.data


class MUSAMatrixBase(_MUSAMatrixCommon, base.MatrixBase):
    def onalloc(self, basedata, offset):
        self.basedata = basedata
        self.data = int(self.basedata) + offset
        self.offset = offset

        if self._initval is not None:
            self._set(self._initval)

        del self._initval

    def _get(self):
        buf = self.backend.xfer_buf((self.nrow, self.leaddim), self.dtype)

        self.backend.musa.memcpy(buf, self.data, self.nbytes)

        return np.require(self._unpack(buf), requirements='O')

    def _set(self, ary):
        buf = self.backend.xfer_buf((self.nrow, self.leaddim), self.dtype)
        self._pack(ary, out=buf)
        self.backend.musa.memcpy(self.data, buf, self.nbytes)


class MUSAMatrixSlice(_MUSAMatrixCommon, base.MatrixSlice):
    @cached_property
    def data(self):
        return int(self.basedata) + self.offset


class MUSAMatrix(MUSAMatrixBase, base.Matrix): pass
class MUSAConstMatrix(MUSAMatrixBase, base.ConstMatrix): pass
class MUSAView(base.View): pass
class MUSAXchgView(base.XchgView): pass


class MUSAXchgMatrix(MUSAMatrix, base.XchgMatrix):
    def __init__(self, backend, dtype, ioshape, initval, extent, tags):
        super().__init__(backend, dtype, ioshape, initval, extent, tags)

        self.elide_copy = backend.mpitype == 'musa-aware'
        if self.elide_copy:
            class HostData:
                __array_interface__ = {
                    'version': 3,
                    'typestr': np.dtype(self.dtype).str,
                    'data': (self.data, False),
                    'shape': (self.nrow, self.ncol)
                }

            self.hdata = np.array(HostData(), copy=False)
        else:
            shape = (self.nrow, self.ncol)
            self.hdata = backend.musa.pagelocked_empty(shape, dtype)


class MUSAGraph(base.Graph):
    def __init__(self, backend):
        super().__init__(backend)

        self.graph = backend.musa.create_graph()
        self.stale_kparams = {}
        self.mpi_events = []

    def _add_mpi_req(self, req, deps):
        super()._add_mpi_req(req, deps)

        if deps:
            event = self.backend.musa.create_event()
            self.graph.add_event_record(event, [self.knodes[d] for d in deps])

            self.mpi_events.append((event, req))

    def _commit(self):
        self.exc_graph = self.graph.instantiate()

    def run(self, stream):
        for node, params in self.stale_kparams.items():
            self.exc_graph.set_kernel_node_params(node, params)

        self.exc_graph.launch(stream)
        self.stale_kparams.clear()

        self._startall(self.mpi_root_reqs)

        for event, req in self.mpi_events:
            event.synchronize()
            req.Start()

        self._waitall(self.mpi_reqs)
