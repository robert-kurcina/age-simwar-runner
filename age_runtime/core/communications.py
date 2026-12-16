"""Compatibility alias; implementation is in strategic.runtime.communications."""
import sys
from strategic.runtime import communications as _implementation

sys.modules[__name__] = _implementation
