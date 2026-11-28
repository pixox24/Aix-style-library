# README visual sources

- Audience: creators choosing a visual direction and developers integrating the Skill.
- Value: select a stable style ID, then apply its visual components while preserving the requested scene.
- Proof: actual style thumbnails from the Skill package and a pre-rendered cross-subject showcase (`cross-subject.webp`).
- First action: inspect a style with `get --id 0001`, or copy a natural-language invocation.
- Theme: a dark editorial gallery, `#0a0b0d` background, `#f3f5f2` text, `#ccff33` accent.

`hero.svg` is a deterministic title, with no scripts, fonts, or external image dependencies. The five images in `style-spectrum.webp` are the library's original thumbnail files, ordered Aix0001 / Aix0012 / Aix0003 / Aix0111 / Aix0006. IDs, names and categories remain selectable text in the README. The gallery makes no cross-model quality claim.

Rebuild the title and thumbnail gallery from the repository root:

```bash
python tools/build_readme_assets.py
```

Pass `--evaluation-root <path>` only when rebuilding `cross-subject.webp` from an external evaluation archive.

Keep essential copy in Markdown. Preview at a 900 px content width and a 360 px mobile viewport, on both light and dark page backgrounds. These assets have opaque backgrounds and work in either GitHub theme.
