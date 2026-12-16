"""Compatibility alias; implementation is in strategic.runtime.novel_interventions."""
import sys
from strategic.runtime import novel_interventions as _implementation

sys.modules[__name__] = _implementation
