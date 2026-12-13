"""Referee entry point for the horizon experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from reference import HorizonPlayer

serve(HorizonPlayer)
