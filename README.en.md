# jee-ppt · Jee吉吉

## v0.101.32-rc.50

The final RC50 build adds first-draft visual preflight, exact chart evidence, and scene asset checks. See the [changelog](CHANGELOG.md).

[Four sample decks and editable PowerPoint files](README.md#作品集).


**A visual reference, rebuilt as an editable slide.**

[Field Notes case](showcase/field-notes/README.md) · [Editable PPTX](showcase/field-notes/reconstructed.pptx) · [Three renders](showcase/field-notes/comparison-triptych.jpg) · [简体中文](README.md)

Field Notes is an original slide with synthetic data. Its chart has an embedded workbook, the contour texture is a replaceable image, and the typography remains editable. The headline change persisted in real PowerPoint after save, close and reopen. The numeric labels outside the chart are editable text and must be updated separately after a workbook edit.

Download the entire case directory and open `index.html` to compare the authored reference, browser rendering and PowerPoint rendering. This showcases one verified workflow, not a quality score or performance guarantee.

The main branch contains jee-ppt v0.101.15. Oil Slide's full-slide prompts guide composition before reconstruction. The optional SlideMuse route rebuilds dense tables and text as native PowerPoint objects. Decorative lettering that relies on brushwork or texture can be a separate, replaceable transparent asset. Body text stays editable. See [reference reconstruction](references/visual-to-editable.md) and [installation](INSTALL.md).
