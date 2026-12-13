---
name: ui-quality
description: Check interface quality while building or reviewing screens in web and mobile apps, covering view states, accessibility, color contrast, adaptive layout and touch targets. Use when a change adds or alters UI; not for brand or visual style choices or for copywriting.
---

# UI quality

Judge an interface by what people can perceive and do with it, on every device, input method and setting the product supports. Start from the project's design system and the platform's standard components: they already handle focus, semantics and text scaling that a custom component has to rebuild. The stack skill says how to build and test each check in its framework; [web UI](references/web.md) covers HTML, CSS and browser checks for any web stack.

## States

Every view that loads, changes or submits data shows each state it can reach:

- Loading: reserve the space, so content does not jump when it arrives.
- Empty: say what is missing and what the person can do next.
- Error: explain it in the person's terms, offer a way to recover, such as retry or edit, and keep what they typed.
- Partial, stale or offline data: mark it as such.
- Success: confirm it when the result is not visible otherwise.

Interactive elements show their pressed, focused, selected and disabled states. Long text, large numbers, translated labels and missing images keep the layout intact: content wraps, grows, or truncates with a way to reach the full value.

## Accessibility

Aim at WCAG 2.2 level AA unless the project sets another target, and hold native screens to the same intent. [Accessibility checks](references/accessibility.md) lists the criteria to verify and how to check each one. In short: every control has a name that says its purpose, everything works with a keyboard and with a screen reader, focus is visible and follows the reading order, and no information depends on color alone.

## Contrast

Compute contrast with the WCAG formula instead of judging it by eye: `python scripts/contrast.py FOREGROUND BACKGROUND` prints the ratio of two hex colors and the thresholds it meets. Text needs at least 4.5:1, and large text 3:1. The boundaries and states of controls, and graphics needed to understand the content, need 3:1 against adjacent colors. Never round up: 4.499:1 does not meet 4.5:1. Check every theme the product has and every state of a control.

## Adaptive layout

- Decide the layout from the space available, not from the device type: phone, tablet, split screen, resized window and both orientations.
- Content reflows into a single column at narrow widths, down to 320 CSS pixels on the web, without horizontal scrolling, except content that needs two dimensions, such as a map or a data table.
- Text grows with the system setting, up to 200% on the web, Dynamic Type on Apple platforms and font scale on Android, without clipping or overlap: adjacent elements stack and rows grow.
- Content and controls stay inside the system's safe areas.

## Touch targets

Make each target at least the platform minimum, padding included: 44 by 44 pt on Apple platforms (60 by 60 pt in visionOS), 48 by 48 dp on Android, and on the web 24 by 24 CSS pixels as the WCAG minimum, with 44 by 44 where the page is meant for touch. Keep small neighboring targets far enough apart that a touch cannot land on the wrong one.

## In the phase pipeline

- Specify: write the states and accessible behaviors a person can observe as scenarios.
- QA script: each procedure includes a keyboard-only pass, a screen reader pass, the largest text size and the narrowest supported width.
- Implement: build each state and its semantics with the component, not afterwards.
- Verify: run those procedures. Automated checkers find only part of these issues, so a clean scan is not the whole check.
- Review: a change that alters UI is reviewed against this skill.

Finish with the states, checks and measurements you covered and the ones you could not run.
