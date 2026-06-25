# Project Instructions

You are working on QuantHQ.

Before making any implementation decisions, read:

docs/requirements.md
docs/design.md
docs/tasks.md
docs/skill.md

These files are the source of truth.

Priority:

1. skill.md
2. requirements.md
3. design.md
4. tasks.md

Important:

- Follow DST methodology.
- TS scoring is core logic.
- Never use future candles.
- Never introduce look-ahead bias.
- Every trade must be explainable.
- Every signal must store reasoning.
- Strategy layer must remain broker-agnostic.
- Backtesting and paper trading should use the same strategy engine.
- Prefer maintainability over complexity.
- Use type hints everywhere.
- Use modular architecture.
- Create tests for strategy logic.

When unsure:
Refer to skill.md.