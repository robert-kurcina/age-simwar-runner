"""Compatibility alias; implementation is in strategic.runtime.draft_compilation."""
import sys
from strategic.runtime import draft_compilation as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
