"""Referee entry point for the flow_control experiment."""

import sys

sys.path[:0] = ["../../bot", "../variants"]

from main import serve
from reference import FlowControl

serve(FlowControl)
