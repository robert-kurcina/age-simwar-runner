"""Compatibility alias; implementation is in narrative.runtime.establishment."""
import sys
from narrative.runtime import establishment as _implementation

sys.modules[__name__] = _implementation
