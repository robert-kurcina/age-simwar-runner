"""Compatibility alias; implementation is in narrative.runtime.dice_allocation."""
import sys
from narrative.runtime import dice_allocation as _implementation

sys.modules[__name__] = _implementation
