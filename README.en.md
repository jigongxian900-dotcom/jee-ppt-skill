# Jee PPT

[**Open the slide reader ↗**](https://jigongxian900-dotcom.github.io/jee-ppt-skill/) · [Download FOLD ↓](https://jigongxian900-dotcom.github.io/jee-ppt-skill/fold/fold.pptx) · [Download N8 ↓](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/night.pptx) · [Installation](INSTALL.md) · [简体中文](README.md)

[![The Sound of a Sheet of Paper. Red accordion folds rise like a sound wave.](docs/fold/page-1.jpg)](https://jigongxian900-dotcom.github.io/jee-ppt-skill/)

**A presentation design skill for AI agents.** Start with a decision, find a visual idea, and carry it across the deck. Keep the parts people will need to change editable in PowerPoint.

[01 · A sound exhibition, six slides](https://jigongxian900-dotcom.github.io/jee-ppt-skill/) · [02 · A night bus, five slides](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/)

## 01 · The Sound of a Sheet of Paper

Drag a stylus across flat paper and you hear friction. Fold the paper and you hear rhythm. Can a first-time visitor to this fictional exhibition make a score without help?

[![Three stations on a six-metre table: listen, try, leave a score.](docs/fold/page-3.jpg)](https://jigongxian900-dotcom.github.io/jee-ppt-skill/#fold/3)

The same folds reappear as an instruction diagram and then as a unit chart. Each fold stands for one visitor. Three groups of sixteen saw different instructions. Who finished? Where did the others stop?

[<img alt="Slide 4: three groups of sixteen" src="docs/fold/page-4.jpg" width="49%">](https://jigongxian900-dotcom.github.io/jee-ppt-skill/#fold/4) [<img alt="Slide 5: the nineteen unfinished attempts" src="docs/fold/page-5.jpg" width="49%">](https://jigongxian900-dotcom.github.io/jee-ppt-skill/#fold/5)

[All six slides, in Chinese](https://jigongxian900-dotcom.github.io/jee-ppt-skill/) · [Before and after a data edit](https://jigongxian900-dotcom.github.io/jee-ppt-skill/#proof) · [PPTX](docs/fold/fold.pptx) · [Source](docs/fold/)

The data is synthetic. Previews are Windows PowerPoint exports. The file contains 79 text boxes, 382 native shapes, one native doughnut chart with an embedded workbook, and six sets of speaker notes. No raster artwork is embedded.

### Try it in PowerPoint

1. Change the gradient on a single fold on the cover.
2. On slide 4, select an individual tally mark. The tallies are shapes: update the counts and percentages separately.
3. On slide 5, right-click the chart, select **Edit Data**, and swap the first two values from 9 and 6 to 6 and 9. The chart changes; external labels and conclusions do not. Save a copy and reopen it to check.

For image-led work, photos and textures can stay replaceable images. See the [reference reconstruction study](showcase/field-notes/README.md).

## 02 · How long should the last bus wait?

[![A fluorescent green N8 bus on a night route, with the proposed 23:04 departure on its display.](docs/night/page-1.jpg)](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/)

Forty passengers walk from a train to the bus stop. Waiting four minutes lets nineteen more people board. Another six minutes helps five. What about the people already on the bus?

[<img alt="Cumulative arrivals at two-minute intervals" src="docs/night/page-2.jpg" width="49%">](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/#night/2) [<img alt="Seat occupancy at two departure times" src="docs/night/page-3.jpg" width="49%">](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/#night/3)

[All five slides, in Chinese](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/) · [Compare native labels](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/#proof) · [PPTX](docs/night/night.pptx) · [Source](docs/night/)

This route is fictional and its data is synthetic. On slide 2, change 35 to 31 in the embedded workbook. The native chart label moves with its marker. External text needs a separate update. The waiting times on slide 4 are lower bounds, counting only passengers present at the start of each interval.

## Install

Clone into your agent’s skills folder. Building PowerPoint files requires Python 3.10+ and the dependencies in [requirements.txt](requirements.txt).

```sh
git clone --depth 1 https://github.com/jigongxian900-dotcom/jee-ppt-skill.git .agents/skills/jee-ppt
```

Follow the [setup guide](INSTALL.md) in an isolated environment, then start a new session. A sample brief:

> Use $jee-ppt to turn these visitor observations into six slides for a curator deciding whether to add a table. Show me the cover and the densest slide first. Deliver a PPTX with notes, native charts, and a list of the labels I need to update by hand.

[Public edition 0.119.2-public.1](PUBLIC-RELEASE.md) · [Skill](SKILL.md) · [Changelog](CHANGELOG.md) · [Earlier samples](showcase/jee-ppt/README.md)

Font substitution can alter the layout. Third-party image generation services receive any prompts and source images you send them. Refer to individual source notices for attribution and licensing of earlier examples and upstream materials.
