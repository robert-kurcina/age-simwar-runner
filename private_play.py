"""Compatibility entry point; implementation is in strategic.runtime.private_play."""
import sys
from strategic.runtime import private_play as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
