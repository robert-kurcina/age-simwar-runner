"""Compatibility alias; implementation is in narrative.runtime.native_dispel."""
import sys
from narrative.runtime import native_dispel as _implementation

sys.modules[__name__] = _implementation
