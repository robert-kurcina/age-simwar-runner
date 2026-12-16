"""Compatibility alias; implementation is in narrative.runtime.hooks."""
import sys
from narrative.runtime import hooks as _implementation

sys.modules[__name__] = _implementation
