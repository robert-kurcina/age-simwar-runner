"""Compatibility alias; implementation is in narrative.runtime.behavior."""
import sys
from narrative.runtime import behavior as _implementation

sys.modules[__name__] = _implementation
