# DesignIntelligence

Generate a small, product-aware web design-token sheet, validate named foreground/background pairs with the WCAG contrast formula, and emit reusable CSS custom properties. The skill keeps design decisions tied to product goals instead of producing an unreviewable catalog.

## Quick start

```bash
npx skills add ahmedalihussein23/design-intelligence-skill
python3 scripts/design_tokens.py examples/research-rtl.json --css /tmp/tokens.css --report /tmp/contrast.json
```

Python 3.10+; standard library only. A contrast failure exits with status `2`; invalid input exits nonzero with a clear error.

## Three profiles

- `examples/saas.json`: information-dense SaaS dashboard palette.
- `examples/research-rtl.json`: RTL research interface with logical CSS direction.
- `examples/commerce.json`: restrained storefront palette.

All example contrast pairs pass the configured threshold. The generator does not infer a brand or assemble a full component system; agents must inspect the product, content, existing components, and user preferences.

## Compatibility

| Target | Status |
|---|---|
| Agent Skills metadata | Validated locally |
| skills CLI | Install command documented; public install of v0.1.1 has not been re-tested |
| Codex / Claude Code / Cursor / Copilot / Gemini CLI | Portable skill format; each runtime not individually exercised |
| CSS generation | Python unit tests and all three profile fixtures passed locally |

## Competitive position

UI UX Pro Max publicly offers broad, multi-platform design intelligence and large style/palette/UX catalogs. Taste and Impeccable offer human-authored art-direction and design-workflow guidance. This tool is deliberately narrower: a deterministic token compiler with explicit contrast pairs, RTL direction, and generated CSS. It does not claim a broader design catalog or superior visual results. No matched visual benchmark was performed.

## Tests and limits

```bash
python3 -m unittest discover -s tests -v
```

Tests cover contrast reference values, invalid tokens, RTL, three sample manifests, and the CLI failure exit. Contrast alone does not establish WCAG conformance or browser accessibility.

Version 0.1.1 fixes the generated spacing variable prefix so spacing tokens use `--space-*` names.

MIT licensed; no third-party code or design assets bundled.
