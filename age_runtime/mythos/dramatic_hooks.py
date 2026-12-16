"""Compatibility alias; implementation is in narrative.runtime.dramatic_hooks."""
import sys
from narrative.runtime import dramatic_hooks as _implementation

sys.modules[__name__] = _implementation
