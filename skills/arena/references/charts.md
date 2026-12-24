# Charts

A chart belongs in the report when it shows Petri something that a sentence can't. This file says which one answers which question, when to leave it out, and how to draw one that the script doesn't.

## Pick by question

`scripts/charts.py` draws the first four, leaves out the ones that would say nothing and prints why. The last three are for you to draw when the question calls for them.

| Chart | The question it answers | Use it when | Leave it out when | Drawn by |
|---|---|---|---|---|
| Bars | Who took more time, calls, tokens or money? | Always | No provider reported that measure | Script |
| Timeline | How did each one work? | Some run made five or more calls | Every run wrote its answer in one go | Script |
| Heatmap | Where is each one strong or weak? | A judge scored two or more criteria | Petri picked by eye, so there are no scores | Script |
| Scatter | Is the extra money or time worth it? | Three or more scored runs | There are two runs, or the tasks differed | Script |
| Lines | Is this getting better over the rounds? | The same arena ran three or more times | There are two rounds; say what changed instead | You |
| Stacked bars | What is this total made of? | The question is about cost, such as cached against new input | The split wouldn't change what Petri does | You |
| Radar | What is the overall profile of each one? | Two or three contenders on five or more criteria, and shape matters more than exact values | The heatmap already shows it | You |

Leave one of the script's charts out with `--without timeline,heatmap,scatter` when it's technically possible but beside the point. In a range, where each run had a different task, leave out the scatter.

## Lay them out

- **One chart per row, at full width:** Petri compares lengths and positions, and half-width charts make that harder. Only round charts, such as radar, may sit side by side, because their width adds nothing.
- **Lead with the chart that carries the answer:** the scatter for "is the small one enough", the timeline for "how do they work". The bars give the detail.
- **Say what a mark means above the chart:** one plain sentence, such as "Each mark is one action". He shouldn't have to ask what a dot is.
- **Put the names on the left and the bars on the right:** names between the bars break up the comparison. The timeline is the exception, because its marks need the whole row.
- **Use the animal's own color in every chart:** `scripts/contenders.py` has them. When a chart also has to show a kind of thing, use shape for it, as the timeline does.
- **Draw only measured numbers:** label anything invented to show a format as made up, in the chart itself.

## Draw one yourself

Write plain HTML and SVG, with no library, so the report works offline and needs no updates. Use T3's theme variables for the colors and fonts of the text, and take the contender colors from `scripts/contenders.py`. Load a library only when the chart needs zooming, maps or thousands of points.

If a data visualization skill is installed, follow it for the details. Look at the result with `html_preview` in the light and dark themes and at phone width before showing it.
