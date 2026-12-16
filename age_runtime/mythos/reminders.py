"""Compatibility alias; implementation is in narrative.runtime.reminders."""
import sys
from narrative.runtime import reminders as _implementation

sys.modules[__name__] = _implementation
