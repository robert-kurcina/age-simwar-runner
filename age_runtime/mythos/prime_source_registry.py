"""Compatibility alias; implementation is in narrative.runtime.prime_source_registry."""
import sys
from narrative.runtime import prime_source_registry as _implementation

sys.modules[__name__] = _implementation
