"""Pico de memoria residente del proceso que ejecuta la vista."""
import os
import sys


def peak_rss_mib():
    if os.name == "nt":
        import ctypes as c
        from ctypes import wintypes as w

        class Counters(c.Structure):
            _fields_ = [
                ("cb", w.DWORD), ("faults", w.DWORD),
                *[(name, c.c_size_t) for name in (
                    "peak_rss", "rss", "peak_paged", "paged",
                    "peak_nonpaged", "nonpaged", "pagefile", "peak_pagefile",
                )],
            ]

        data = Counters()
        data.cb = c.sizeof(data)
        get_process = c.windll.kernel32.GetCurrentProcess
        get_process.restype = w.HANDLE
        query = c.windll.psapi.GetProcessMemoryInfo
        query.argtypes = [w.HANDLE, c.POINTER(Counters), w.DWORD]
        return round(data.peak_rss / (1024 * 1024), 2) if query(get_process(), c.byref(data), data.cb) else None

    import resource
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(peak / (1024 * 1024 if sys.platform == "darwin" else 1024), 2)
