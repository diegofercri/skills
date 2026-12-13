## Security hardening

This phase is an addition to swarm-forge, whose roles do not cover security.

- Apply the security skill to the changed paths: trust boundaries, input validation, authentication and authorization, secrets, injection, unsafe deserialization, and dependencies the change adds.
- Prove each fix with a failing test first when the stack allows it. Report what you cannot prove, with its evidence and the condition that makes it exploitable.
- A full security audit is out of scope unless the card asks for one.

Gate: every provable vulnerability the change introduces is fixed or reported.
