"""Retain TemporaryDirectory contents for the bounded C2R1 oracle."""

import tempfile


class RetainedTemporaryDirectory(tempfile.TemporaryDirectory):
    def cleanup(self):
        # Detach TemporaryDirectory's deletion finalizer.  C2R1 retains all
        # compiler probes and generated libraries as execution evidence.
        self._finalizer.detach()


tempfile.TemporaryDirectory = RetainedTemporaryDirectory
