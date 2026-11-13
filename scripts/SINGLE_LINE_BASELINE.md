# Opt-in single-line baseline contract

For a deliberately single-line, sufficiently wide label, set `single_line: true` in its text primitive. This disables native PPTX word wrapping. With no explicit `line_height`, native spacing is1.0. Explicit `line_height` always wins. Unmarked text keeps the previous default1.4 and wrap behavior. A line break or non-boolean flag is rejected.

This is not automatic classification: no-newline does not prove that text fits. Check final Office glyph bounds/overflow and actual browser render. Never mark narrow paragraphs or multiline headlines. Existing fixed layer contracts with explicit1.4 must not be silently rewritten: they correctly fail if a newly opted-in label violates them. Update such a contract only as an intentional design change. No global default or font replacement was made.

Evidence: baseline experiment under two-case-output/isolated-baseline-test; YaHei dark-ink top goes from261px to253px vsHTML255px, preserving font/box. About2px difference remains, not pixel-identical parity.
