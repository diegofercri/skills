## QA script

For each feature, describe how to check it end to end in `spec/<card-slug>.qa.md`.

- Describe user-visible workflows step by step: inputs, outputs and observable states.
- Everything runs through the user interface: screens, the command line, or commands the product exposes to its users. Never call internal APIs.
- QA turns this procedure into scripts later, so write it for someone who cannot read the code.

Gate: every scenario that a user can observe has a procedure.
