# Atom and RSS extension element

Nothing here is registered anywhere. The namespace is a name under the project's own site.

## Rule

- Namespace: `https://wptk.github.io/C3L/ns/feed` (this is only an identifier; it is not required to resolve).
- Element: `c3l:score`, with no attributes and no children. Its text is exactly a C3L string `N/350`: no spaces, no
  leading zero, 1 to 350, denominator 350.
- It may appear at most once in an Atom `entry` or an RSS `item`, and says the score of that entry. It may also be
  used by a feed reader in other places, but this convention only defines those two.
- A reader ignores a `c3l:score` element whose text is not a valid C3L string.

[`c3l-feed.rng`](c3l-feed.rng) is the RELAX NG fragment (XML syntax). It defines `c3l.score`; on its own it
validates a single element. `atom-example.rng` and `rss-example.rng` are small wrapper schemas that include the
fragment, so the example feeds can be validated as whole documents. They are not complete Atom or RSS schemas.

`check.py` validates `atom-example.xml` and `rss-example.xml` with `xmllint --relaxng` and with `jing`, then checks
that ten bad values (0, 351, no denominator, wrong denominator, leading zero, spaces, a decimal, empty text, a
word) and a duplicated element are rejected by both. `xmllint` and `jing` are installed with apt
(`libxml2-utils`, `jing`).

The Atom example uses the Unix epoch in `updated` because Atom requires the element; it has no meaning.
