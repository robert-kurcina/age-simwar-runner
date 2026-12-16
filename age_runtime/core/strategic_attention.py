"""Compatibility alias; implementation is in strategic.runtime.strategic_attention."""
import sys
from strategic.runtime import strategic_attention as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
