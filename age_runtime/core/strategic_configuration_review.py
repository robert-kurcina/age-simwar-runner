"""Compatibility alias; implementation is in strategic.runtime.strategic_configuration_review."""
import sys
from strategic.runtime import strategic_configuration_review as _implementation

sys.modules[__name__] = _implementation
