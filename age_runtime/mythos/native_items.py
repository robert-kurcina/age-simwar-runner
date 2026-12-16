"""Compatibility alias; implementation is in narrative.runtime.native_items."""
import sys
from narrative.runtime import native_items as _implementation

sys.modules[__name__] = _implementation
