# Web UI

How to meet and check the [UI quality](../SKILL.md) criteria in HTML, CSS and the browser, whatever the framework. [Accessibility checks](accessibility.md) lists the WCAG criteria; this file adds the web techniques, the criteria that only pages have and the automated checks. The stack skill shows how its framework produces the markup.

## Page

- `<html lang>` names the page's language (WCAG 3.1.1, A), and a passage in another language carries its own `lang` (3.1.2, AA).
- Every page has a `<title>` that says what it is (2.4.2, A). A client-side router updates it on each navigation.
- The viewport meta tag never blocks zoom: no `user-scalable=no` and no `maximum-scale` below 2, which fail resize text (1.4.4). `width=device-width, initial-scale=1` is enough.
- Landmarks (`header`, `nav`, `main`, `footer`) and a single heading outline let assistive technology jump through the page. A skip link to `main` gives keyboard users the same shortcut (2.4.1, A).
- Each `id` is unique: a duplicate breaks the `for`, `aria-labelledby` and `aria-describedby` references that point at it.

## States

- Reserve the space of media before it loads, with `width` and `height` attributes on `img`, `video` and `iframe`, or with CSS `aspect-ratio`. Content that pushes the page down as it arrives is measured as Cumulative Layout Shift, which web.dev rates good at 0.1 or less for the 75th percentile of page loads. Only field data or a lab trace gives that number.
- A result, a save or a count that appears without a page load goes into a live region: an element with `role="status"` that is already in the page before its text changes (4.1.3, technique ARIA22). Keep `role="alert"` for errors that need attention at once.
- On a form error, keep what the person typed, mark each invalid field with `aria-invalid="true"`, connect its message with `aria-describedby`, and move focus to the first invalid field or to a summary of the errors.
- `disabled` takes a control out of the tab order. `aria-disabled="true"` keeps it focusable, so people can reach it and read why it is unavailable; the script then ignores its activation.

## Accessibility

- Use the native element for the job: `button` for actions, `a` with `href` for navigation, `label` for inputs, `fieldset` and `legend` for groups, and `dialog` for dialogs. They bring keyboard behavior and roles. ARIA roles do not: a role promises behavior that your script has to provide.
- The visible label text is part of the accessible name (2.5.3, A), so speech users can say what they see. An icon-only button needs a name, such as visually hidden text. A decorative icon gets `aria-hidden="true"`, and a decorative image `alt=""`.
- Fields that ask for the person's own data carry the matching `autocomplete` token, such as `email` or `postal-code` (1.3.5, AA).
- Style `:focus-visible`, and never remove `outline` without a replacement that meets 3:1. Keep the DOM order equal to the visual order, and avoid a positive `tabindex`.
- Sticky headers and footers must not hide the focused element entirely (2.4.11, AA; hiding none of it is 2.4.12, AAA): a `scroll-padding` as large as they are keeps it in view (technique C43).
- A `dialog` opened with `showModal()` makes the rest of the page inert and closes with Esc. Check that focus returns to the control that opened it.
- Content that appears on hover or focus, such as a tooltip, can be dismissed without moving the pointer or the focus, usually with Esc; stays while the pointer moves onto it; and stays until it is dismissed or no longer relevant (1.4.13, AA).
- Stop non-essential animation under `@media (prefers-reduced-motion: reduce)`.

## Contrast

- Measure computed colors, in the browser's developer tools or with `scripts/contrast.py`, for each state (`:hover`, `:focus-visible`, `:disabled`), each theme (`prefers-color-scheme`) and placeholder text.
- In forced colors mode, `@media (forced-colors: active)`, the browser replaces the page's colors and turns `box-shadow` off, so a focus ring drawn only with `box-shadow` disappears. Draw focus with `outline`, which stays and takes a system color.

## Adaptive layout

- Size text in `rem` or `em`, so the reader's default size and zoom apply, and let containers grow with their text instead of fixing their height.
- Lay out with wrapping flex rows, grids built with `minmax()` and `auto-fit`, and container queries (`@container`) for components placed in spaces of different widths. Keep media queries on width for changes to the whole page.
- With `viewport-fit=cover` in the viewport meta tag, pad the edges with `env(safe-area-inset-top)` and its right, bottom and left siblings, so content stays clear of notches and rounded corners.

## Touch targets

Grow the hit area with padding, not only the icon, to at least 24 by 24 CSS pixels (2.5.8), and to 44 by 44 where the page is meant for touch. `@media (pointer: coarse)` matches devices whose main pointer is a finger.

## Automated checks

Run these in the end-to-end suite at every state a procedure reaches, with menus, dialogs and error messages open: a scanner sees only what is rendered at that moment.

- axe-core through `@axe-core/playwright`. The tags select WCAG A and AA rules up to 2.2; `wcag22aa` adds the target size rule, and best-practice rules such as landmarks and skip links are left out.

  ```ts
  import AxeBuilder from '@axe-core/playwright';

  const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
    .analyze();
  expect(results.violations).toEqual([]);
  ```

- Reflow: after `page.setViewportSize({ width: 320, height: 640 })`, `document.documentElement.scrollWidth` must not exceed its `clientWidth`.
- Keyboard: press `Tab` with `page.keyboard.press('Tab')` along the procedure and assert the expected element with `toBeFocused()`.
- Preferences: `page.emulateMedia()` with `colorScheme: 'dark'`, `reducedMotion: 'reduce'`, `forcedColors: 'active'` or `contrast: 'more'`, then repeat the checks that depend on them.
- Locate elements with `getByRole` and `getByLabel`: a control without a name or a role then fails the script.

A clean scan covers part of the criteria. The keyboard, screen reader, text size and narrow width passes of the QA procedures still run by hand.

## Sources

- [WCAG 2.2](https://www.w3.org/TR/WCAG22/), with techniques [ARIA22](https://www.w3.org/WAI/WCAG22/Techniques/aria/ARIA22) and [C43](https://www.w3.org/WAI/WCAG22/Techniques/css/C43), and the [ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/practices/read-me-first/).
- MDN: [viewport meta tag](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/meta/name/viewport), [`dialog`](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/dialog), [`forced-colors`](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/forced-colors) and [`env()`](https://developer.mozilla.org/en-US/docs/Web/CSS/env).
- web.dev: [Cumulative Layout Shift](https://web.dev/articles/cls).
- Playwright: [accessibility testing](https://playwright.dev/docs/accessibility-testing); axe-core 4.14 for its rule tags.

Checked on 2026-12-13.
