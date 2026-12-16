"""Compatibility alias; implementation is in narrative.runtime.spatial."""
import sys
from narrative.runtime import spatial as _implementation

sys.modules[__name__] = _implementation
