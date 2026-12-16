"""Compatibility alias; implementation is in strategic.runtime.canonical_batch."""
import sys
from strategic.runtime import canonical_batch as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
