---
name: configure
description: Set up Tehtu Accounts for a company. Runs the onboard skill from its first step to check company setup status, guide missing setup steps, and suggest the next accounting workflow. Use when the user explicitly runs the configure skill to set up Tehtu Accounts or on first plugin run.
disable-model-invocation: true
compatibility: Requires the connected Tehtu Accounts MCP tools.
---

# Configure Tehtu Accounts

`configure` is the standard setup entry point for the Tehtu Accounts plugin.

Load the `onboard` skill and follow it from its first step. Do not ask the user
which setup workflow to run. Follow `onboard`'s company-selection, prepare and
commit approval, role hand-off, and completion rules unchanged.

If the user is already mid-onboarding in this conversation, continue from the
current step instead of restarting from the beginning. Add no extra setup rules
here; keep all setup logic in `onboard`.
