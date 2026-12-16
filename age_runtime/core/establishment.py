"""Compatibility alias; implementation is in strategic.runtime.establishment."""
import sys
from strategic.runtime import establishment as _implementation

sys.modules[__name__] = _implementation
