# When does the ranking winner lose the queue?

One false alarm costs one unit. Use the column for the relative cost of missing a push. A higher AP can coexist with lower recall at the recorded threshold. These are fixed thresholds, with no retuning.

| Capacity | 1× miss | 2× | 3× | 5× | 10× |
|---|---|---|---|---|---|
| 300 | No fit | No fit | No fit | No fit | No fit |
| 302 | nested | nested | nested | nested | nested |
| 332 | nested | events | events | events | events |
| 357 | nested | events | events | windowGBDT | windowGBDT |
| 400 | nested | events | events | windowGBDT | windowGBDT |

[Try the interactive demo](https://himanshu748.github.io/tabpfn-workshop/triage/) · [Reproduce the comparison](https://github.com/himanshu748/tabpfn-workshop/blob/main/STUDIES.md)
