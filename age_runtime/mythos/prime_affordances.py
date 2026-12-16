"""Compatibility alias; implementation is in narrative.runtime.prime_affordances."""
import sys
from narrative.runtime import prime_affordances as _implementation

sys.modules[__name__] = _implementation
