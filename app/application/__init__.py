"""Application layer: use-case orchestration.

Contains the agent orchestration service (planning + tool-calling loop),
the conversation memory service, and the tool registry. This layer depends
on domain abstractions (``app.domain.ports.Tool``) and on the OpenAI client
wrapper, but never on FastAPI.
"""
