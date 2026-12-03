# Token contract

Input requires `name`, `direction`, a `colors` object of `#RRGGBB` strings, and `contrast_pairs` containing named foreground/background references. Optional `spacing` and `radius` entries are named numeric values. Token names are lowercase and hyphenated.

The CLI emits CSS custom properties and contrast calculations using the WCAG 2.x relative-luminance formula. It reports each pair as pass/fail at the requested threshold (default 4.5:1). This is a limited color calculation—not conformance certification, a complete WCAG evaluation, or a substitute for browser testing.
