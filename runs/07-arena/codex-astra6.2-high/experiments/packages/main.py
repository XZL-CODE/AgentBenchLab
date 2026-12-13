"""Referee entry point for the packages experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from assign import CoordinatedPlayer

serve(CoordinatedPlayer)
