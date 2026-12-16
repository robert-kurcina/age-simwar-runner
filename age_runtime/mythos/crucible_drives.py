"""Compatibility alias; implementation is in narrative.runtime.crucible_drives."""
import sys
from narrative.runtime import crucible_drives as _implementation

sys.modules[__name__] = _implementation
