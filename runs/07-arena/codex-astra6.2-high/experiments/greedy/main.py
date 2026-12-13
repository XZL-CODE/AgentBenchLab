"""Referee entry point for the greedy experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from reference import Greedy

serve(Greedy)
