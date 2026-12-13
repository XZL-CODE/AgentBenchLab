"""Referee entry point for the hybrid experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from reference import HybridPlayer

serve(HybridPlayer)
