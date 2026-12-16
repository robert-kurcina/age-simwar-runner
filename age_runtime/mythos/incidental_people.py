"""Compatibility alias; implementation is in narrative.runtime.incidental_people."""
import sys
from narrative.runtime import incidental_people as _implementation

sys.modules[__name__] = _implementation
