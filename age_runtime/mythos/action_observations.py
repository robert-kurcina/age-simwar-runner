"""Compatibility alias; implementation is in narrative.runtime.action_observations."""
import sys
from narrative.runtime import action_observations as _implementation

sys.modules[__name__] = _implementation
