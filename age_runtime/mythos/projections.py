"""Compatibility alias; implementation is in narrative.runtime.projections."""
import sys
from narrative.runtime import projections as _implementation

sys.modules[__name__] = _implementation
