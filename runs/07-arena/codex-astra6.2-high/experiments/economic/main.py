"""Referee entry point for the economic experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from openers import Economic

serve(Economic)
