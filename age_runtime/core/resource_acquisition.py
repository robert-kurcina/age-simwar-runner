"""Compatibility alias; implementation is in strategic.runtime.resource_acquisition."""
import sys
from strategic.runtime import resource_acquisition as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
