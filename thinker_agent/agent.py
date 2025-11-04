"""Thinker Agent - Main entry point for ADK web interface."""

from .thinker import thinker_agent

# Export as root_agent for ADK web interface compatibility
root_agent = thinker_agent
