"""Compatibility alias; implementation is in narrative.runtime.native_silver."""
import sys
from narrative.runtime import native_silver as _implementation

sys.modules[__name__] = _implementation
