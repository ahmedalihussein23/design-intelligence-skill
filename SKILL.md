---
name: design-intelligence
description: Create or refine a product-specific design system from a small token brief, including color roles, type and spacing scales, responsive component rules, and RTL-ready logical properties. Use when starting or unifying a web UI; use DesignRescue for repairing an existing page and preserve its identity unless asked otherwise.
---

# DesignIntelligence

Turn product context into explicit design decisions that can be checked and reused. Do not produce a generic palette without understanding audience, task, content density, and brand constraints.

## Workflow

1. Inspect the app, routes, framework, existing tokens, content and interaction patterns. Record the required direction, language, density, and accessibility constraints.
2. Choose a visual direction using a short rationale. Name roles (surface, text, action, status) rather than scattering raw colors.
3. Build a small token manifest with `examples/` and run `scripts/design_tokens.py`. Resolve every failed text/background contrast pair before using the generated CSS.
4. Implement components with CSS logical properties (`margin-inline`, `padding-block`, `inset-inline`) so direction changes do not break layout. Use `dir="rtl"` only where content requires it; do not reverse icons or numbers indiscriminately.
5. Check real content, keyboard focus, visible states, narrow widths, and light/dark themes if supported. Run the project's tests and report the measured checks.

## Rules

- Do not treat a palette as a full design system. Include component, hierarchy, content, and interaction decisions.
- Do not present contrast ratios as a complete accessibility audit.
- Prefer a few tested tokens over a large unmaintainable catalog.
- Read [references/token-contract.md](references/token-contract.md) for the JSON contract and contrast calculation limits.
