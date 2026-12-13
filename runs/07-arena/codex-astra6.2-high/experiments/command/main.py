"""Referee entry point for the command experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from command import Commander

serve(Commander)
