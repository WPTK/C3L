# Git commit trailer and notes

Nothing here is registered anywhere.

## Rule

- Trailer: `C3L-Score: 267/350` in the trailer block (the last paragraph) of a commit message, in the format that
  `git interpret-trailers` reads. The token is `C3L-Score`, case-insensitive for readers, and the value is a C3L
  string `N/350`. One trailer per commit; a reader ignores a commit with two or an invalid one.
- Notes: a subject paragraph, then the same trailer line, as the note, in the notes ref `refs/notes/c3l`, added after the fact
  without rewriting the commit:

  ```
  git notes --ref=c3l add -m "C3L rating" -m "C3L-Score: 267/350" <commit>
  git notes --ref=c3l show <commit> | git interpret-trailers --parse
  ```

  A note is read with the same trailer rule, so it needs a subject paragraph first (git does not read a one-paragraph text as a trailer block). When a commit has both, the trailer wins.

`check.py` creates a throwaway repository, makes one commit with a trailer and one with a note, reads both back with
`git interpret-trailers --parse`, and parses the value with the C3L string rules. It also checks that a commit with
a body that only mentions the token in prose is not read as having a score, and compares `parse_trailer` in
`../c3l_protocols.py` with git on the same messages.
