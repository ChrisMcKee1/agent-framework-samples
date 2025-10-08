"""DevUI discoverable azure_foundry_agent module

This module exports the agent for DevUI CLI discovery.
DevUI automatically imports this module and discovers the 'agent' variable.
"""
from .agent import agent

__all__ = ["agent"]
