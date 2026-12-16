"""Compatibility alias; implementation is in narrative.runtime.locks."""
import sys
from narrative.runtime import locks as _implementation

sys.modules[__name__] = _implementation
