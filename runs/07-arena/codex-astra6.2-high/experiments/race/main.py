"""Referee entry point for the race experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from reference import RacePlayer

serve(RacePlayer)
