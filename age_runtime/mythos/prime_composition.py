"""Compatibility alias; implementation is in narrative.runtime.prime_composition."""
import sys
from narrative.runtime import prime_composition as _implementation

sys.modules[__name__] = _implementation
