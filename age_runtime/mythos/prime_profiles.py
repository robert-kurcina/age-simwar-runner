"""Compatibility alias; implementation is in narrative.runtime.prime_profiles."""
import sys
from narrative.runtime import prime_profiles as _implementation

sys.modules[__name__] = _implementation
