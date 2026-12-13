"""Referee entry point for the rush_open experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from openers import Rush

serve(Rush)
