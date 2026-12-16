"""Compatibility alias; implementation is in narrative.runtime.private_pacing."""
import sys
from narrative.runtime import private_pacing as _implementation

sys.modules[__name__] = _implementation
