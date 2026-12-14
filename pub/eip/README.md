# EIP-style document

`eip-0.md` has the structure of an Ethereum Improvement Proposal: front matter in the required order,
then Abstract, Motivation, Specification, Rationale, Backwards Compatibility, Test Cases, Reference
Implementation, Security Considerations and Copyright. It is EIP-style only. The number `0` is a
placeholder, it has not been submitted, and the discussion link is a placeholder too.

EIPs must be released under a CC0 waiver. This project is MIT-licensed, so the Copyright section
keeps the MIT notice and says why. The `created` header holds `@BUILD_DATE@`; the build fills in the
date of the build.

Check with eipw (https://github.com/ethereum/eipw), installed with `cargo install eipw --version
0.11.0 --locked`:

```sh
sed "s/@BUILD_DATE@/$(date -u +%Y-%m-%d)/" pub/eip/eip-0.md > eip-0.md
eipw -A markdown-spell -A markdown-copyright eip-0.md
```

Two rules are allowed to fail, because they cannot apply to a document outside the EIP repository:

* `markdown-spell`: the dictionary does not know C3L, WPTK, CCCL, IMDb, Metacritic or StoryGraph.
* `markdown-copyright`: the Copyright section has to be the CC0 sentence and nothing else.

Every other default rule passes.

Computed values are Markdown links to the anchor `#check` whose title is the expression:
`[TEXT](#check "EXPRESSION")`. They render as links to the page itself; `tests/test_publishing_numbers.py`
checks each one.
