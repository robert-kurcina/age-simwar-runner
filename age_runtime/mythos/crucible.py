"""Compatibility alias; implementation is in narrative.runtime.crucible."""
import sys
from narrative.runtime import crucible as _implementation

sys.modules[__name__] = _implementation
