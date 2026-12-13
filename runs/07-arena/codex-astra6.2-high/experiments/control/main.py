"""Referee entry point for the control experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from reference import ControlPlayer

serve(ControlPlayer)
