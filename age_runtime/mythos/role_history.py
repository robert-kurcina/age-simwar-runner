"""Compatibility alias; implementation is in narrative.runtime.role_history."""
import sys
from narrative.runtime import role_history as _implementation

sys.modules[__name__] = _implementation
