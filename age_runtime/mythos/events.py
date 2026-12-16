"""Compatibility alias; implementation is in narrative.runtime.events."""
import sys
from narrative.runtime import events as _implementation

sys.modules[__name__] = _implementation
