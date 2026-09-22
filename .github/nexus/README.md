# Nexus AI Coordination Hub

This directory defines the coordination protocol for cooperating AI systems.

`private/` contains task packets and delegation policy intended for authorized workers. Do not publish its contents.

The hub does not assume that any particular external AI is connected. A role packet can be handed to Gemini, Claude, Manus, ChatGPT, local agents, or other approved systems through their supported integration.

Every worker must return:
1. changed artifacts or a proposed patch,
2. validation evidence,
3. documentation,
4. unresolved questions,
5. suggested next delegation.
