"""Compatibility alias; implementation is in narrative.runtime.drama_awards."""
import sys
from narrative.runtime import drama_awards as _implementation

sys.modules[__name__] = _implementation
