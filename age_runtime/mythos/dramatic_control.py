"""Compatibility alias; implementation is in narrative.runtime.dramatic_control."""
import sys
from narrative.runtime import dramatic_control as _implementation

sys.modules[__name__] = _implementation
