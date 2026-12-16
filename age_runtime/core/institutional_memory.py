"""Compatibility alias; implementation is in strategic.runtime.institutional_memory."""
import sys
from strategic.runtime import institutional_memory as _implementation

sys.modules[__name__] = _implementation
