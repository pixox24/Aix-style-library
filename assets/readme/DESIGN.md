# README visual sources

- Audience: creators choosing a visual direction or poster typography lockup, and developers integrating the Skill.
- Value: select a stable style ID (`Aix0001–Aix0160`) and display type ID (`T001–T036`), then compile three-axis poster prompts while preserving the requested subject and copy.
- Proof: real finished posters (`poster-showcase.webp`, `poster-commercial.webp`), three-axis fusion pairs (`triad-anatomy.webp`), real style thumbnails (`style-spectrum.webp`), cross-subject consistency (`cross-subject.webp`), and display type specimens (`typography-spectrum.webp`).
- First action: browse the online gallery (`https://aix-style.vercel.app`), inspect a style with `get --id 0012`, or copy a natural-language invocation.
- Theme: dark studio gallery (`#0a0b0d` background, `#13161a` surface, `#f3f5f2` ink, `#ccff33` accent, `#a3aba3` muted).

Rebuild deterministic SVG modules and thumbnail/specimen/poster boards from the repository root:

```bash
uv run --with pillow python3 tools/build_readme_assets.py
```

`poster-showcase.webp`, `poster-commercial.webp`, and `triad-anatomy.webp` are built when local `showcase/` and `commercial_20/` directories are present. Pass `--evaluation-root <path>` only when rebuilding `cross-subject.webp` from an external evaluation archive.

Keep essential copy, commands, and links in Markdown. Preview at a `900px` desktop content width and a `360px` mobile viewport on both light and dark GitHub themes.
