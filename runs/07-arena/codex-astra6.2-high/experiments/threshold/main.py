"""Referee entry point for the threshold experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from thresholds import ThresholdPlayer

serve(ThresholdPlayer)
