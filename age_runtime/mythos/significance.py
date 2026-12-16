"""Compatibility alias; implementation is in narrative.runtime.significance."""
import sys
from narrative.runtime import significance as _implementation

sys.modules[__name__] = _implementation
