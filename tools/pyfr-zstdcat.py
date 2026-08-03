#!/usr/bin/env python3
"""Stream a Zstandard frame to stdout using the system libzstd."""

import ctypes
import sys


class InBuffer(ctypes.Structure):
    _fields_ = [
        ("src", ctypes.c_void_p),
        ("size", ctypes.c_size_t),
        ("pos", ctypes.c_size_t),
    ]


class OutBuffer(ctypes.Structure):
    _fields_ = [
        ("dst", ctypes.c_void_p),
        ("size", ctypes.c_size_t),
        ("pos", ctypes.c_size_t),
    ]


def main() -> int:
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} ARCHIVE.tar.zst", file=sys.stderr)
        return 2

    zstd = ctypes.CDLL("libzstd.so.1")
    zstd.ZSTD_createDStream.restype = ctypes.c_void_p
    zstd.ZSTD_initDStream.argtypes = [ctypes.c_void_p]
    zstd.ZSTD_initDStream.restype = ctypes.c_size_t
    zstd.ZSTD_decompressStream.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(OutBuffer),
        ctypes.POINTER(InBuffer),
    ]
    zstd.ZSTD_decompressStream.restype = ctypes.c_size_t
    zstd.ZSTD_isError.argtypes = [ctypes.c_size_t]
    zstd.ZSTD_isError.restype = ctypes.c_uint
    zstd.ZSTD_getErrorName.argtypes = [ctypes.c_size_t]
    zstd.ZSTD_getErrorName.restype = ctypes.c_char_p
    zstd.ZSTD_freeDStream.argtypes = [ctypes.c_void_p]

    stream = zstd.ZSTD_createDStream()
    if not stream:
        raise RuntimeError("ZSTD_createDStream failed")

    def check(code: int) -> int:
        if zstd.ZSTD_isError(code):
            name = zstd.ZSTD_getErrorName(code).decode("utf-8", "replace")
            raise RuntimeError(f"libzstd: {name}")
        return code

    try:
        check(zstd.ZSTD_initDStream(stream))
        remaining = 1
        with open(sys.argv[1], "rb") as src:
            while chunk := src.read(1 << 20):
                in_data = ctypes.create_string_buffer(chunk)
                inbuf = InBuffer(ctypes.addressof(in_data), len(chunk), 0)
                while inbuf.pos < inbuf.size:
                    out_data = ctypes.create_string_buffer(1 << 20)
                    outbuf = OutBuffer(ctypes.addressof(out_data), len(out_data), 0)
                    remaining = check(
                        zstd.ZSTD_decompressStream(
                            stream, ctypes.byref(outbuf), ctypes.byref(inbuf)
                        )
                    )
                    sys.stdout.buffer.write(out_data.raw[: outbuf.pos])
        if remaining != 0:
            raise RuntimeError("truncated Zstandard frame")
        sys.stdout.buffer.flush()
    finally:
        zstd.ZSTD_freeDStream(stream)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
