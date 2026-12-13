# Accessibility checks

Success criteria of WCAG 2.2 with their level, and a way to check each one. Native screens follow the same intent; the platform sections add what differs.

## Perceivable

| Check | WCAG | How |
|---|---|---|
| Images and icons that carry meaning have a text alternative; decorative ones are hidden from assistive technology | 1.1.1 (A) | Screen reader pass |
| Structure shown visually, such as headings, lists, tables and labels, is also exposed to assistive technology | 1.3.1 (A) | Inspect the accessibility tree |
| Content works in both orientations unless one is essential | 1.3.4 (AA) | Rotate the device or the window |
| Color is never the only way to show information, a state or an action | 1.4.1 (A) | View the screen in grayscale |
| Text contrast at least 4.5:1, large text 3:1 | 1.4.3 (AA) | `scripts/contrast.py` |
| Text resizes to 200% without losing content or function | 1.4.4 (AA) | Browser zoom, largest system text size |
| Content reflows at 320 CSS pixels wide, or 256 high for horizontal content, without scrolling in two directions | 1.4.10 (AA) | Narrow viewport |
| Control boundaries, control states and meaningful graphics reach 3:1 against adjacent colors | 1.4.11 (AA) | `scripts/contrast.py` |
| Nothing is lost with line height at 1.5, paragraph spacing at 2, letter spacing at 0.12 and word spacing at 0.16 times the font size | 1.4.12 (AA) | Style override with those values |

## Operable

| Check | WCAG | How |
|---|---|---|
| Everything works with a keyboard alone, and focus never gets trapped | 2.1.1, 2.1.2 (A) | Keyboard-only pass |
| Nothing flashes more than three times in any second | 2.3.1 (A) | Review animations |
| Motion started by an interaction can be turned off; follow the system's reduced-motion setting | 2.3.3 (AAA) | Turn on reduced motion |
| Focus moves in an order that keeps meaning and operation | 2.4.3 (A) | Tab through the view |
| The focus indicator is visible | 2.4.7 (AA) | Keyboard pass in every theme |
| A focused element is never entirely hidden by sticky headers, banners or sheets | 2.4.11 (AA) | Keyboard pass with overlays open |
| Pointer targets measure at least 24 by 24 CSS pixels, or have the spacing the criterion allows for smaller ones | 2.5.8 (AA) | Measure in the browser's developer tools |

## Understandable and robust

| Check | WCAG | How |
|---|---|---|
| Inputs have labels or instructions | 3.3.2 (A) | Screen reader pass on each form |
| An error detected automatically names the field and describes the problem in text | 3.3.1 (A) | Submit invalid data |
| A known correction is suggested, unless that defeats security or the purpose of the input | 3.3.3 (AA) | Submit invalid data |
| Every control exposes its name, role, value and state changes | 4.1.2 (A) | Inspect the accessibility tree |
| Status messages, such as "saved" or "3 results", are announced without moving focus | 4.1.3 (AA) | Screen reader pass |

## Contrast formula

Relative luminance of an sRGB color: divide each 8-bit channel by 255; a channel at or below 0.04045 becomes c / 12.92, any other becomes ((c + 0.055) / 1.055) ^ 2.4; then L = 0.2126 R + 0.7152 G + 0.0722 B. The contrast ratio is (L1 + 0.05) / (L2 + 0.05), where L1 is the lighter color. Large text means at least 18 pt, or 14 pt bold, about 24 and 18.5 CSS pixels. Compare the unrounded ratio with the threshold. Blend a translucent color over its real background before measuring it.

## Android

- Touch targets of at least 48 by 48 dp.
- Contrast of at least 4.5:1 for text under 18sp, or bold under 14sp, and 3:1 for other text.
- Describe each element's purpose, not its looks, without repeating its type: "Submit", not "Submit button". Text elements need no description. Keep descriptions unique, and hide purely decorative elements from accessibility services.
- Check with TalkBack and the largest font size.

## Apple platforms

- Hit regions of at least 44 by 44 pt, 60 by 60 pt in visionOS.
- Support Dynamic Type: at large sizes, adjacent views stack and rows grow instead of clipping text.
- Respect safe areas, and choose the layout from size classes, not from device type or orientation.
- Check with VoiceOver and the largest text size.

## Sources

- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) and its Understanding documents for [contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), [relative luminance](https://www.w3.org/WAI/WCAG22/Understanding/relative-luminance.html) and [target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).
- [Android: make apps more accessible](https://developer.android.com/guide/topics/ui/accessibility/apps).
- Apple Human Interface Guidelines: [buttons](https://developer.apple.com/design/human-interface-guidelines/buttons) and [layout](https://developer.apple.com/design/human-interface-guidelines/layout).

Checked on 2026-12-13.
