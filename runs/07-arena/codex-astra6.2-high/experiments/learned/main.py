"""Referee entry point for the learned experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from learned import LearnedPlayer

serve(LearnedPlayer)
