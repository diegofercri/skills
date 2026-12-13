#!/usr/bin/env python3
"""WCAG 2.2 contrast ratio of two opaque sRGB colors.

Usage: python contrast.py FOREGROUND BACKGROUND
Colors are hex, #rgb or #rrggbb; the # is optional.
"""
import math
import sys

THRESHOLDS = (('text', 4.5), ('large text', 3.0), ('non-text', 3.0))


def parse(color):
    value = color.strip().removeprefix('#')
    if len(value) == 3:
        value = ''.join(digit * 2 for digit in value)
    if len(value) != 6 or any(digit not in '0123456789abcdefABCDEF' for digit in value):
        raise ValueError(f'not a hex color: {color}')
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def luminance(rgb):
    def linear(channel):
        c = channel / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    red, green, blue = (linear(channel) for channel in rgb)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def ratio(first, second):
    lighter, darker = sorted((luminance(parse(first)), luminance(parse(second))), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def report(value):
    """Truncate instead of rounding, so a failing ratio never prints as a passing one."""
    lines = [f'{math.floor(value * 1000) / 1000:.3f}:1']
    lines += [f'{name} ({minimum:g}:1): {"pass" if value >= minimum else "fail"}' for name, minimum in THRESHOLDS]
    return '\n'.join(lines)


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        print(report(ratio(*argv)))
    except ValueError as error:
        print(f'error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
