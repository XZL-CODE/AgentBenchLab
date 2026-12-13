"""Referee entry point for the invest experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from openers import Investor

serve(Investor)
