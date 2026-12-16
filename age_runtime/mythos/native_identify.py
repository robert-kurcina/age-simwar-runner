"""Compatibility alias; implementation is in narrative.runtime.native_identify."""
import sys
from narrative.runtime import native_identify as _implementation

sys.modules[__name__] = _implementation
