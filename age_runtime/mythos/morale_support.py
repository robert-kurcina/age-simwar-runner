"""Compatibility alias; implementation is in narrative.runtime.morale_support."""
import sys
from narrative.runtime import morale_support as _implementation

sys.modules[__name__] = _implementation
