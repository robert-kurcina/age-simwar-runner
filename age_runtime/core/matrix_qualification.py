"""Compatibility alias; implementation is in strategic.runtime.matrix_qualification."""
import sys
from strategic.runtime import matrix_qualification as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
