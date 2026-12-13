# Structure review

Review the structure of a change in four passes, in this order, and fix what each pass finds before starting the next. Every fix preserves behavior.

1. UI and core: core rules run and are tested with no UI or IO involved. For each value the UI shows from application state, the UI asks the domain function that knows it instead of recomputing the rule.
2. Dependency direction: judge it with [responsibility and contracts](decisions.md), and break every dependency cycle.
3. Information hiding: modules expose only the concepts their callers need and keep their representation and invariants inside.
4. Local quality, where names, control flow, duplication or error handling blur the architecture: apply [code quality](../../code-quality/SKILL.md).

Two defects recur:

- An adapter re-derives a rule the domain already answers. It should call the owning module and only translate the answer for its medium.
- A policy module that only tests call, while an adapter duplicates its logic. Connect the adapter to it or remove it.

Where the project's tools allow, add lightweight automated checks for forbidden imports, dependency direction and cycles. Their allow-lists describe the intended design: when the correct fix is for an adapter to call inward, update the allow-list instead of working around it.
