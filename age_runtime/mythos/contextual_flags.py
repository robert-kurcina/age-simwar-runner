"""Compatibility alias; implementation is in narrative.runtime.contextual_flags."""
import sys
from narrative.runtime import contextual_flags as _implementation

sys.modules[__name__] = _implementation
