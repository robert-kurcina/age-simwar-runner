"""Compatibility alias; implementation is in strategic.runtime.presets."""
import sys
from strategic.runtime import presets as _implementation

sys.modules[__name__] = _implementation
