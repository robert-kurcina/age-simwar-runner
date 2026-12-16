"""Compatibility alias; implementation is in narrative.runtime.prime_semantic_library."""
import sys
from narrative.runtime import prime_semantic_library as _implementation

sys.modules[__name__] = _implementation
