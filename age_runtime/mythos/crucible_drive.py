"""Compatibility alias; implementation is in narrative.runtime.crucible_drive."""
import sys
from narrative.runtime import crucible_drive as _implementation

sys.modules[__name__] = _implementation
