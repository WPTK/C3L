# Org mode

`c3l.org` is the specification as an Org document. The reference algorithms are Babel `python`
source blocks, one after each algorithm, run when the document is exported, so the output shows
their results. Each block uses only the standard library.

```sh
emacs --batch -Q \
  --eval "(require 'org)" \
  --eval "(setq org-confirm-babel-evaluate nil org-babel-python-command \"python3\")" \
  --eval "(org-babel-do-load-languages 'org-babel-load-languages '((python . t)))" \
  --visit pub/org/c3l.org -f org-html-export-to-html
```

This writes `pub/org/c3l.html` next to the source (do not commit it); the build script exports in a
temporary directory instead. Tested with Emacs 29.3 and Org 9.6.15.

Computed values are `@@html:<span data-check="EXPRESSION">@@TEXT@@html:</span>@@`.
`tests/test_publishing_numbers.py` checks them and also runs the Babel blocks against `c3l` for all
350 scores.
