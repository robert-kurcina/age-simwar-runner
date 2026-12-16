"""Compatibility entry point; implementation is in strategic.runtime.source_compiler."""
import sys
from strategic.runtime import source_compiler as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
