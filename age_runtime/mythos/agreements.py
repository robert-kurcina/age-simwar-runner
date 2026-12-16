"""Compatibility alias; implementation is in narrative.runtime.agreements."""
import sys
from narrative.runtime import agreements as _implementation

sys.modules[__name__] = _implementation
