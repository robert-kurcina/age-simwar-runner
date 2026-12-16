"""Compatibility alias; implementation is in strategic.runtime.visualization."""
import sys
from strategic.runtime import visualization as _implementation

sys.modules[__name__] = _implementation
