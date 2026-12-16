"""Compatibility entry point; implementation is in strategic.runtime.play."""
import sys
from strategic.runtime import play as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
