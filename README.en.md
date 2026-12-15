# jee-ppt · Jee吉吉

[**Jee · Selected works ↗**](https://jigongxian900-dotcom.github.io/jee-charts-skill/studio/#ppt)　Brand / Presentations / Interactive charts

## 0.119.2-public.1 · Selected public edition

Based on 0.119.2. Preserve the approved reference, make trial edits in a copy, and compare the result with the original render. Line and doughnut charts remain editable PowerPoint objects. [Public edition and verification notes](PUBLIC-RELEASE.md).

### Earlier release: v0.101.32-rc.50

The final RC50 build adds first-draft visual preflight, exact chart evidence, and scene asset checks. See the [changelog](CHANGELOG.md).

[Four sample decks and editable PowerPoint files](README.md#作品集).


**A visual reference, rebuilt as an editable slide.**

[Field Notes case](showcase/field-notes/README.md) · [Editable PPTX](showcase/field-notes/reconstructed.pptx) · [Three renders](showcase/field-notes/comparison-triptych.jpg) · [简体中文](README.md)

Field Notes is an original slide with synthetic data. Its chart has an embedded workbook, the contour texture is a replaceable image, and the typography remains editable. The headline change persisted in real PowerPoint after save, close and reopen. The numeric labels outside the chart are editable text and must be updated separately after a workbook edit.

Download the entire case directory and open `index.html` to compare the authored reference, browser rendering and PowerPoint rendering. This showcases one verified workflow, not a quality score or performance guarantee.

Decorative lettering that relies on brushwork or texture can be a separate, replaceable transparent asset. Body text stays editable. See [reference reconstruction](references/visual-to-editable.md) and [installation](INSTALL.md).
