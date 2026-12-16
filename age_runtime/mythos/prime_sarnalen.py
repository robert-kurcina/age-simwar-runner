"""Compatibility alias; implementation is in narrative.runtime.prime_sarnalen."""
import sys
from narrative.runtime import prime_sarnalen as _implementation

sys.modules[__name__] = _implementation
