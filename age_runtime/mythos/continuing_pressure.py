"""Compatibility alias; implementation is in narrative.runtime.continuing_pressure."""
import sys
from narrative.runtime import continuing_pressure as _implementation

sys.modules[__name__] = _implementation
