# Sphinx

A Sphinx project in reStructuredText. The worked examples are doctests, run by `sphinx.ext.doctest`
against the reference implementation in `src/c3l`.

```sh
pip install sphinx==9.1.1
sphinx-build -W --keep-going -b html pub/sphinx build/html
sphinx-build -W --keep-going -b doctest pub/sphinx build/doctest
```

`-W` turns every warning into an error. Computed values in the running text are written with a small
role defined in `conf.py`:

```rst
:check:`TEXT <EXPRESSION>`
```

It shows TEXT; `tests/test_publishing_numbers.py` evaluates each EXPRESSION and also checks every
`>>> print(EXPRESSION)` doctest.
