from ctypes import (POINTER, Structure, addressof, byref, create_string_buffer,
                    c_char, c_char_p, c_float, c_int, c_size_t, c_uint,
                    c_ulonglong, c_void_p)
from uuid import UUID

import numpy as np

from pyfr.ctypesutil import LibWrapper


class MUSAError(Exception): pass
class MUSAInvalidValue(MUSAError): pass
class MUSAOutofMemory(MUSAError): pass
class MUSANotInitalized(MUSAError): pass
class MUSANoDevice(MUSAError): pass
class MUSAInvalidDevice(MUSAError): pass
class MUSAECCUncorrectable(MUSAError): pass
class MUSAErrorInvalidPTX(MUSAError): pass
class MUSAErrorUnsupportedPTXVersion(MUSAError): pass
class MUSAOSError(MUSAError, OSError): pass
class MUSAInvalidHandle(MUSAError): pass
class MUSAIllegalAddress(MUSAError): pass
class MUSALaunchOutOfResources(MUSAError): pass
class MUSALaunchFailed(MUSAError): pass
class MUSAErrorNotSupported(MUSAError): pass
class MUSASystemDriverMismatch(MUSAError): pass


class MUSAKernelNodeParams(Structure):
    _fields_ = [
        ('func', c_void_p),
        ('grid', c_uint * 3),
        ('block', c_uint * 3),
        ('shared_mem_bytes', c_uint),
        ('kernel_params', POINTER(c_void_p)),
        ('extra', POINTER(c_void_p))
    ]

    def __init__(self, func, grid, block, sharedb):
        super().__init__()

        self._func = func
        self._args = args = [atype() for atype in func.argtypes]
        self._arg_ptrs = (c_void_p * len(args))(*map(addressof, args))

        self.func = int(func)
        self.grid[:] = grid
        self.block[:] = block
        self.shared_mem_bytes = sharedb
        self.kernel_params = self._arg_ptrs

    def set_arg(self, i, v):
        self._args[i].value = getattr(v, '_as_parameter_', v)

    def set_args(self, *kargs, start=0):
        for i, v in enumerate(kargs, start=start):
            self.set_arg(i, v)


class MUSAMemcpy3D(Structure):
    _fields_ = [
        ('src_x_in_bytes', c_size_t),
        ('src_y', c_size_t),
        ('src_z', c_size_t),
        ('src_lod', c_size_t),
        ('src_memory_type', c_int),
        ('src_host', c_void_p),
        ('src_device', c_void_p),
        ('src_array', c_void_p),
        ('_reserved_0', c_void_p),
        ('src_pitch', c_size_t),
        ('src_height', c_size_t),
        ('dst_x_in_bytes', c_size_t),
        ('dst_y', c_size_t),
        ('dst_z', c_size_t),
        ('dst_lod', c_size_t),
        ('dst_memory_type', c_int),
        ('dst_host', c_void_p),
        ('dst_device', c_void_p),
        ('dst_array', c_void_p),
        ('_reserved_1', c_void_p),
        ('dst_pitch', c_size_t),
        ('dst_height', c_size_t),
        ('width_in_bytes', c_size_t),
        ('height', c_size_t),
        ('depth', c_size_t)
    ]


class MUSAMemsetNodeParams(Structure):
    _fields_ = [
        ('dst', c_void_p),
        ('pitch', c_size_t),
        ('value', c_uint),
        ('element_size', c_uint),
        ('width', c_size_t),
        ('height', c_size_t)
    ]


class MUSAWrappers(LibWrapper):
    _libname = 'musa'

    _statuses = {
        1: MUSAInvalidValue,
        2: MUSAOutofMemory,
        3: MUSANotInitalized,
        100: MUSANoDevice,
        101: MUSAInvalidDevice,
        214: MUSAECCUncorrectable,
        218: MUSAErrorInvalidPTX,
        222: MUSAErrorUnsupportedPTXVersion,
        304: MUSAOSError,
        400: MUSAInvalidHandle,
        700: MUSAIllegalAddress,
        701: MUSALaunchOutOfResources,
        719: MUSALaunchFailed,
        801: MUSAErrorNotSupported,
        803: MUSASystemDriverMismatch,
        '*': MUSAError
    }

    COMPUTE_CAPABILITY_MAJOR = 75
    COMPUTE_CAPABILITY_MINOR = 76
    EVENT_DEFAULT = 0
    EVENT_DISABLE_TIMING = 2
    FUNC_ATTR_SHARED_SIZE_BYTES = 1
    FUNC_ATTR_LOCAL_SIZE_BYTES = 3
    FUNC_ATTR_NUM_REGS = 4
    FUNC_ATTR_MAX_DYNAMIC_SHARED_SIZE_BYTES = 8
    FUNC_ATTR_PREFERRED_SHARED_MEMORY_CARVEOUT = 9
    MEMORYTYPE_UNIFIED = 4

    _functions = [
        (c_int, 'muInit', c_int),
        (c_int, 'muDriverGetVersion', POINTER(c_int)),
        (c_int, 'muDeviceGet', POINTER(c_int), c_int),
        (c_int, 'muDeviceGetCount', POINTER(c_int)),
        (c_int, 'muDeviceGetAttribute', POINTER(c_int), c_int, c_int),
        (c_int, 'muDeviceGetName', c_char_p, c_int, c_int),
        (c_int, 'muDeviceGetUuid_v2', 16*c_char, c_int),
        (c_int, 'muDevicePrimaryCtxRetain', POINTER(c_void_p), c_int),
        (c_int, 'muDevicePrimaryCtxRelease_v2', c_int),
        (c_int, 'muCtxSetCurrent', c_void_p),
        (c_int, 'muMemGetInfo_v2', POINTER(c_size_t), POINTER(c_size_t)),
        (c_int, 'muMemAlloc_v2', POINTER(c_void_p), c_size_t),
        (c_int, 'muMemFree_v2', c_void_p),
        (c_int, 'muMemAllocHost_v2', POINTER(c_void_p), c_size_t),
        (c_int, 'muMemFreeHost', c_void_p),
        (c_int, 'muMemcpy', c_void_p, c_void_p, c_size_t),
        (c_int, 'muMemcpyAsync', c_void_p, c_void_p, c_size_t, c_void_p),
        (c_int, 'muMemsetD8_v2', c_void_p, c_char, c_size_t),
        (c_int, 'muMemsetD8Async', c_void_p, c_char, c_size_t, c_void_p),
        (c_int, 'muStreamCreate', POINTER(c_void_p), c_uint),
        (c_int, 'muStreamDestroy_v2', c_void_p),
        (c_int, 'muStreamBeginCapture_v2', c_void_p, c_uint),
        (c_int, 'muStreamEndCapture', c_void_p, POINTER(c_void_p)),
        (c_int, 'muStreamSynchronize', c_void_p),
        (c_int, 'muEventCreate', POINTER(c_void_p), c_uint),
        (c_int, 'muEventDestroy_v2', c_void_p),
        (c_int, 'muEventRecord', c_void_p, c_void_p),
        (c_int, 'muEventSynchronize', c_void_p),
        (c_int, 'muEventElapsedTime', POINTER(c_float), c_void_p, c_void_p),
        (c_int, 'muModuleLoadDataEx', POINTER(c_void_p), c_char_p, c_uint,
         POINTER(c_int), POINTER(c_void_p)),
        (c_int, 'muModuleLoadData', POINTER(c_void_p), c_char_p),
        (c_int, 'muModuleLoadFatBinary', POINTER(c_void_p), c_char_p),
        (c_int, 'muModuleUnload', c_void_p),
        (c_int, 'muModuleGetFunction', POINTER(c_void_p), c_void_p, c_char_p),
        (c_int, 'muLaunchKernel', c_void_p, c_uint, c_uint, c_uint, c_uint,
         c_uint, c_uint, c_uint, c_void_p, POINTER(c_void_p), c_void_p),
        (c_int, 'muFuncGetAttribute', POINTER(c_int), c_int, c_void_p),
        (c_int, 'muFuncSetAttribute', c_void_p, c_int, c_int),
        (c_int, 'muGraphCreate', POINTER(c_void_p), c_uint),
        (c_int, 'muGraphDestroy', c_void_p),
        (c_int, 'muGraphAddEmptyNode', POINTER(c_void_p), c_void_p,
         POINTER(c_void_p), c_size_t),
        (c_int, 'muGraphAddEventRecordNode', POINTER(c_void_p), c_void_p,
         POINTER(c_void_p), c_size_t, c_void_p),
        (c_int, 'muGraphAddKernelNode_v2', POINTER(c_void_p), c_void_p,
         POINTER(c_void_p), c_size_t, POINTER(MUSAKernelNodeParams)),
        (c_int, 'muGraphAddChildGraphNode', POINTER(c_void_p), c_void_p,
         POINTER(c_void_p), c_size_t, c_void_p),
        (c_int, 'muGraphAddMemcpyNode', POINTER(c_void_p), c_void_p,
         POINTER(c_void_p), c_size_t, POINTER(MUSAMemcpy3D), c_void_p),
        (c_int, 'muGraphAddMemsetNode', POINTER(c_void_p), c_void_p,
         POINTER(c_void_p), c_size_t, POINTER(MUSAMemsetNodeParams), c_void_p),
        (c_int, 'muGraphInstantiateWithFlags', POINTER(c_void_p), c_void_p,
         c_ulonglong),
        (c_int, 'muGraphExecKernelNodeSetParams_v2', c_void_p, c_void_p,
         POINTER(MUSAKernelNodeParams)),
        (c_int, 'muGraphExecDestroy', c_void_p),
        (c_int, 'muGraphLaunch', c_void_p, c_void_p)
    ]

    def _transname(self, name):
        return name.removesuffix('_v2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        version = c_int()
        self.muDriverGetVersion(version)

        major, minor = version.value // 1000, (version.value % 1000) // 10
        if (major, minor) < (1, 0):
            raise RuntimeError(f'MUSA version {major}.{minor} < 1.0')


class _MUSABase:
    _destroyfn = None

    def __init__(self, musa, ptr):
        self.musa = musa
        self._as_parameter_ = ptr.value

    def __del__(self):
        if self._destroyfn:
            try:
                if self.musa.ctx:
                    getattr(self.musa.lib, self._destroyfn)(self)
            except AttributeError:
                pass

    def __int__(self):
        return self._as_parameter_


class MUSADevAlloc(_MUSABase):
    _destroyfn = 'muMemFree'

    def __init__(self, musa, nbytes):
        ptr = c_void_p()
        musa.lib.muMemAlloc(ptr, nbytes)

        super().__init__(musa, ptr)
        self.nbytes = nbytes


class MUSAHostAlloc(_MUSABase):
    _destroyfn = 'muMemFreeHost'

    def __init__(self, musa, nbytes):
        self.nbytes = nbytes

        ptr = c_void_p()
        musa.lib.muMemAllocHost(ptr, nbytes)

        super().__init__(musa, ptr)


class MUSAStream(_MUSABase):
    _destroyfn = 'muStreamDestroy'

    def __init__(self, musa):
        ptr = c_void_p()
        musa.lib.muStreamCreate(ptr, 0)

        super().__init__(musa, ptr)

    def begin_capture(self):
        self.musa.lib.muStreamBeginCapture(self, 0)

    def end_capture(self):
        graph = c_void_p()
        self.musa.lib.muStreamEndCapture(self, graph)

        return MUSAGraph(self.musa, graph)

    def synchronize(self):
        self.musa.lib.muStreamSynchronize(self)


class MUSAEvent(_MUSABase):
    _destroyfn = 'muEventDestroy'

    def __init__(self, musa, timing=False):
        if timing:
            flags = musa.lib.EVENT_DEFAULT
        else:
            flags = musa.lib.EVENT_DISABLE_TIMING

        ptr = c_void_p()
        musa.lib.muEventCreate(ptr, flags)

        super().__init__(musa, ptr)

    def record(self, stream):
        self.musa.lib.muEventRecord(self, stream)

    def synchronize(self):
        self.musa.lib.muEventSynchronize(self)

    def elapsed_time(self, start):
        dt = c_float()
        self.musa.lib.muEventElapsedTime(dt, start, self)

        return dt.value / 1e3


class MUSAModule(_MUSABase):
    _destroyfn = 'muModuleUnload'

    def __init__(self, musa, code):
        ptr = c_void_p()
        musa.lib.muModuleLoadData(ptr, code)

        super().__init__(musa, ptr)

    def get_function(self, name, argspec):
        return MUSAFunction(self.musa, self, name, argspec)


class MUSAFunction(_MUSABase):
    def __init__(self, musa, module, name, argtypes):
        ptr = c_void_p()
        musa.lib.muModuleGetFunction(ptr, module, name.encode())

        super().__init__(musa, ptr)

        self.nreg = self._get_attr('num_regs')
        self.shared_mem = self._get_attr('shared_size_bytes')
        self.local_mem = self._get_attr('local_size_bytes')

        self.module = module
        self.argtypes = list(argtypes)

    def _get_attr(self, attr):
        attr = getattr(self.musa.lib, f'FUNC_ATTR_{attr.upper()}')

        v = c_int()
        self.musa.lib.muFuncGetAttribute(byref(v), attr, self)

        return v.value

    def _set_attr(self, attr, val):
        attr = getattr(self.musa.lib, f'FUNC_ATTR_{attr.upper()}')
        self.musa.lib.muFuncSetAttribute(self, attr, val)

    def set_shared_size(self, *, dynm_shared=0, carveout=None):
        self._set_attr('max_dynamic_shared_size_bytes', dynm_shared)

        if carveout is not None:
            self._set_attr('preferred_shared_memory_carveout', carveout)

    def make_params(self, grid, block, sharedb=0):
        return MUSAKernelNodeParams(self, grid, block, sharedb)

    def exec_async(self, stream, params):
        self.musa.lib.muLaunchKernel(self, *params.grid, *params.block,
                                     params.shared_mem_bytes, stream,
                                     params.kernel_params, None)


class MUSAGraph(_MUSABase):
    _destroyfn = 'muGraphDestroy'

    def __init__(self, musa, ptr=None):
        if ptr is None:
            ptr = c_void_p()
            musa.lib.muGraphCreate(ptr, 0)

        super().__init__(musa, ptr)

    @staticmethod
    def _make_deps(deps):
        if deps:
            return (c_void_p * len(deps))(*deps), len(deps)
        else:
            return None, 0

    def add_empty(self, deps=None):
        ptr = c_void_p()
        self.musa.lib.muGraphAddEmptyNode(ptr, self, *self._make_deps(deps))

        return ptr.value

    def add_event_record(self, event, deps=None):
        ptr = c_void_p()
        self.musa.lib.muGraphAddEventRecordNode(ptr, self,
                                                *self._make_deps(deps), event)

        return ptr.value

    def add_kernel(self, kparams, deps=None):
        ptr = c_void_p()
        self.musa.lib.muGraphAddKernelNode(ptr, self, *self._make_deps(deps),
                                           kparams)

        return ptr.value

    def add_memcpy(self, dst, src, nbytes, deps=None):
        if isinstance(dst, (np.ndarray, np.generic)):
            dst = dst.ctypes.data
        else:
            dst = getattr(dst, '_as_parameter_', dst)

        if isinstance(src, (np.ndarray, np.generic)):
            src = src.ctypes.data
        else:
            src = getattr(src, '_as_parameter_', src)

        params = MUSAMemcpy3D()
        params.src_memory_type = self.musa.lib.MEMORYTYPE_UNIFIED
        params.src_device = int(src)
        params.dst_memory_type = self.musa.lib.MEMORYTYPE_UNIFIED
        params.dst_device = int(dst)
        params.width_in_bytes = nbytes
        params.height = 1
        params.depth = 1

        ptr = c_void_p()
        self.musa.lib.muGraphAddMemcpyNode(ptr, self, *self._make_deps(deps),
                                           params, self.musa.ctx)

        return ptr.value

    def add_memset(self, dst, val, nbytes, deps=None):
        dst = getattr(dst, '_as_parameter_', dst)

        params = MUSAMemsetNodeParams()
        params.dst = int(dst)
        params.pitch = 0
        params.value = val
        params.element_size = 1
        params.width = nbytes
        params.height = 1

        ptr = c_void_p()
        self.musa.lib.muGraphAddMemsetNode(ptr, self, *self._make_deps(deps),
                                           params, self.musa.ctx)

        return ptr.value

    def add_graph(self, graph, deps=None):
        ptr = c_void_p()
        self.musa.lib.muGraphAddChildGraphNode(ptr, self,
                                               *self._make_deps(deps), graph)

        return ptr.value

    def instantiate(self):
        return MUSAExecGraph(self.musa, self)


class MUSAExecGraph(_MUSABase):
    _destroyfn = 'muGraphExecDestroy'

    def __init__(self, musa, graph):
        ptr = c_void_p()
        musa.lib.muGraphInstantiateWithFlags(ptr, graph, 0)

        super().__init__(musa, ptr)

        self.graph = graph

    def set_kernel_node_params(self, node, kparams):
        self.musa.lib.muGraphExecKernelNodeSetParams(self, node, kparams)

    def launch(self, stream):
        self.musa.lib.muGraphLaunch(self, stream)


class MUSA:
    def __init__(self):
        self.lib = MUSAWrappers()
        self.ctx = c_void_p()

        self.lib.muInit(0)

    def __del__(self):
        if getattr(self, 'ctx', None):
            self.lib.muDevicePrimaryCtxRelease(self.dev)
            self.ctx = None

    def device_count(self):
        count = c_int()
        self.lib.muDeviceGetCount(count)

        return count.value

    def device_uuid(self, devid):
        dev = c_int()
        self.lib.muDeviceGet(dev, devid)

        buf = create_string_buffer(16)
        self.lib.muDeviceGetUuid(buf, dev)

        return UUID(bytes=buf.raw)

    def set_device(self, devid):
        if self.ctx:
            raise RuntimeError('Device has already been set')

        dev = c_int()
        self.lib.muDeviceGet(dev, devid)
        self.lib.muDevicePrimaryCtxRetain(self.ctx, dev)
        self.lib.muCtxSetCurrent(self.ctx)
        self.dev = dev.value

    def device_name(self):
        buf = create_string_buffer(256)
        self.lib.muDeviceGetName(buf, 256, self.dev)
        return buf.value.decode()

    def compute_capability(self):
        dev, lib = self.dev, self.lib

        major, minor = c_int(), c_int()
        lib.muDeviceGetAttribute(major, lib.COMPUTE_CAPABILITY_MAJOR, dev)
        lib.muDeviceGetAttribute(minor, lib.COMPUTE_CAPABILITY_MINOR, dev)

        return major.value, minor.value

    def mem_info(self):
        free, total = c_size_t(), c_size_t()
        self.lib.muMemGetInfo(free, total)
        return free.value, total.value

    def mem_alloc(self, nbytes):
        return MUSADevAlloc(self, nbytes)

    def pagelocked_empty(self, shape, dtype):
        nbytes = np.prod(shape)*np.dtype(dtype).itemsize

        alloc = MUSAHostAlloc(self, nbytes)
        alloc.__array_interface__ = {
            'version': 3,
            'typestr': np.dtype(dtype).str,
            'data': (int(alloc), False),
            'shape': tuple(shape)
        }

        return np.array(alloc, copy=False)

    def memcpy(self, dst, src, nbytes, stream=None):
        if isinstance(dst, (np.ndarray, np.generic)):
            dst = dst.ctypes.data

        if isinstance(src, (np.ndarray, np.generic)):
            src = src.ctypes.data

        if stream is None:
            self.lib.muMemcpy(dst, src, nbytes)
        else:
            self.lib.muMemcpyAsync(dst, src, nbytes, stream)

    def memset(self, dst, val, nbytes, stream=None):
        if stream is None:
            self.lib.muMemsetD8(dst, val, nbytes)
        else:
            self.lib.muMemsetD8Async(dst, val, nbytes, stream)

    def load_module(self, code):
        return MUSAModule(self, code)

    def create_stream(self):
        return MUSAStream(self)

    def create_event(self, timing=False):
        return MUSAEvent(self, timing)

    def create_graph(self):
        return MUSAGraph(self)
