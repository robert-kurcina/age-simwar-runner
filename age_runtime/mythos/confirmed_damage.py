"""Compatibility alias; implementation is in narrative.runtime.confirmed_damage."""
import sys
from narrative.runtime import confirmed_damage as _implementation

sys.modules[__name__] = _implementation
