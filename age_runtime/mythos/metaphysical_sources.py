"""Compatibility alias; implementation is in narrative.runtime.metaphysical_sources."""
import sys
from narrative.runtime import metaphysical_sources as _implementation

sys.modules[__name__] = _implementation
