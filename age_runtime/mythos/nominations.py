"""Compatibility alias; implementation is in narrative.runtime.nominations."""
import sys
from narrative.runtime import nominations as _implementation

sys.modules[__name__] = _implementation
