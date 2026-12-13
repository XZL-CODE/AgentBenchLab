"""Referee entry point for the oneply experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from reference import SearchPlayer

serve(SearchPlayer)
