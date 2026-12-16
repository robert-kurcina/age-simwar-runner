"""Compatibility alias; implementation is in narrative.runtime.spatial_extension."""
import sys
from narrative.runtime import spatial_extension as _implementation

sys.modules[__name__] = _implementation
