"""Compatibility alias; implementation is in narrative.runtime.admission."""
import sys
from narrative.runtime import admission as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
