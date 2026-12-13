## Structure

Improve boundaries without changing behavior. Review in four passes and fix what each one finds:

1. UI and core: core rules run and are tested with no UI or IO involved. For each value the UI shows from application state, the UI asks the domain function that knows it instead of recomputing the rule.
2. Dependency direction: modules near IO depend on policy, never the reverse. No cycles, and no framework, persistence or transport types crossing into policy.
3. Information hiding: modules expose only the concepts their callers need and keep representation and invariants inside.
4. Local quality, where names, control flow, duplication or error handling blur the architecture.

- An adapter never re-derives a rule the domain already answers: it calls the owning module and only translates the answer for its medium.
- A policy module that only tests call, while an adapter duplicates its logic, is a defect: connect the adapter to it or remove it.
- Add lightweight automated checks where the stack allows: forbidden imports, dependency direction and cycles. Their allow-lists describe the intended design: when the correct fix is for an adapter to call inward, update the allow-list instead of working around it.

Gate: no open defect from the four passes; tests green.
