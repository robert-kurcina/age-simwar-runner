"""Compatibility alias; implementation is in narrative.runtime.object_actions."""
import sys
from narrative.runtime import object_actions as _implementation

sys.modules[__name__] = _implementation
