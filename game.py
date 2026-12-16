"""Compatibility entry point; implementation is in narrative.runtime.game."""
import sys
from narrative.runtime import game as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
