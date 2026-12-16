"""Compatibility alias; implementation is in strategic.runtime.dynamic_developments."""
import sys
from strategic.runtime import dynamic_developments as _implementation

sys.modules[__name__] = _implementation
