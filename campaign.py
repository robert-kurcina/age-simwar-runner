"""Compatibility entry point; implementation is in strategic.runtime.campaign."""
import sys
from strategic.runtime import campaign as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
