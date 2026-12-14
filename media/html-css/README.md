# Calculator in HTML and CSS

`index.html` has no script. A `<select>` lists the 350 scores. For each score there is a
hidden result block and one CSS rule that shows it when that option is checked, using `:has()`:

    form:has(option[value="267"]:checked) .r267 { display: block; }

The result shows the serialization, the band and its range, half stars, quarter stars,
10-point and 100-point values. Open the file from disk: the page carries its own styles, in
the site's black, white and grey, with Arimo when it is available. It also links
`../../base.css`, which supplies Arimo on the deployed site and is skipped when missing.

Needs a browser with `:has()` (Chrome 105, Safari 15.4, Firefox 121 or later).

Regenerate: `python media/html-css/generate.py`. Check in a browser:

    pip install playwright
    python media/html-css/check.py --all

The check loads the page from disk in Chromium, selects scores, compares the visible rows
with the reference implementation, and confirms there is no `<script>` element and no event
handler attribute. It uses an installed browser (`--channel chrome`, the default;
`--channel msedge` on Windows). CI and the build script check all 350 scores; without `--all`
it checks a sample that includes every band boundary.
