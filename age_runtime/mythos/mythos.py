"""Compatibility alias; implementation is in narrative.runtime.mythos."""
import sys
from narrative.runtime import mythos as _implementation

sys.modules[__name__] = _implementation
