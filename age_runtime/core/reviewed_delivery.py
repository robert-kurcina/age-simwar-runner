"""Compatibility alias; implementation is in strategic.runtime.reviewed_delivery."""
import sys
from strategic.runtime import reviewed_delivery as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
