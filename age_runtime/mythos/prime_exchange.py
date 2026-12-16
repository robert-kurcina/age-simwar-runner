"""Compatibility alias; implementation is in narrative.runtime.prime_exchange."""
import sys
from narrative.runtime import prime_exchange as _implementation

sys.modules[__name__] = _implementation
