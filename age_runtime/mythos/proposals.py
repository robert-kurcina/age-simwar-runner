"""Compatibility alias; implementation is in narrative.runtime.proposals."""
import sys
from narrative.runtime import proposals as _implementation

sys.modules[__name__] = _implementation
