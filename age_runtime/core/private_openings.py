"""Compatibility alias; implementation is in strategic.runtime.private_openings."""
import sys
from strategic.runtime import private_openings as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
