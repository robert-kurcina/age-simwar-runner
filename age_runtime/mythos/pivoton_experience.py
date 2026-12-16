"""Compatibility alias; implementation is in narrative.runtime.pivoton_experience."""
import sys
from narrative.runtime import pivoton_experience as _implementation

sys.modules[__name__] = _implementation
