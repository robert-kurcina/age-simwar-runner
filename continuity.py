"""Compatibility entry point; implementation is in strategic.runtime.continuity."""
import sys
from strategic.runtime import continuity as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
