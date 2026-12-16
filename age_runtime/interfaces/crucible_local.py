"""Compatibility alias; implementation is in narrative.runtime.crucible_local."""
import sys
from narrative.runtime import crucible_local as _implementation

sys.modules[__name__] = _implementation
