"""Compatibility alias; implementation is in narrative.runtime.native_float."""
import sys
from narrative.runtime import native_float as _implementation

sys.modules[__name__] = _implementation
