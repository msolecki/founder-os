# Jurisdiction packs

A pack is one file, `packs/<code>/sources.yaml`: the topics the Legal and Tax
Navigators track in one country, and the official sources `facts-refresh` may
check them against. A pack holds no facts. Facts are dated notes in the
founder's own vault (`<agents_dir>/<navigator>/facts/`), written from
`references/memory/templates/fact.md`, because a fact shipped in a package
would go stale on every install at once.

Packs today: `pl` (Poland).

## Adding a country
1. Copy `pl/sources.yaml` to `<code>/sources.yaml`.
2. Keep `id` and `agent` per topic; replace titles and sources.
3. Sources must be official (government, legislature, regulator, EU) and
   `https://`. A law firm's blog is a fine read; it is not a source here.
4. Run `python3 -m unittest tests.test_role_memory` from the repository root.
