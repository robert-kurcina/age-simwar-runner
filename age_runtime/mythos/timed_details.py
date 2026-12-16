"""Compatibility alias; implementation is in narrative.runtime.timed_details."""
import sys
from narrative.runtime import timed_details as _implementation

sys.modules[__name__] = _implementation
