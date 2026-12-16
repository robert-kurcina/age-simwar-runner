"""Compatibility alias; implementation is in narrative.runtime.native_combat_magic."""
import sys
from narrative.runtime import native_combat_magic as _implementation

sys.modules[__name__] = _implementation
