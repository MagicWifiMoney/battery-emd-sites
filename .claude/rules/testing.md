# How much testing

- Run the `pipeline/test_*.py` files for what you changed, once, then all of them once at the end.
- Don't benchmark, compare old and new, or re-run passing tests unless Jake asks. After a later edit, re-run only what it affects.
- For a bug that's hard to reproduce, or a risky change (price fetching, affiliate links, deploy settings), check as much as you need to.
- This limits repeat checking only. Every check, review and live check this repo requires still applies.
