"""Referee entry point for the campaign experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from campaign import FieldPlayer

serve(FieldPlayer)
