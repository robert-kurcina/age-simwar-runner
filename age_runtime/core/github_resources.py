"""Compatibility alias; implementation is in strategic.runtime.github_resources."""
import sys
from strategic.runtime import github_resources as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
