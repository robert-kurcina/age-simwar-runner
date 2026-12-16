"""Compatibility alias; implementation is in narrative.runtime.demeanor_review."""
import sys
from narrative.runtime import demeanor_review as _implementation

sys.modules[__name__] = _implementation
