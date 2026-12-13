"""Referee entry point for the flow_open experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from openers import Flow

serve(Flow)
