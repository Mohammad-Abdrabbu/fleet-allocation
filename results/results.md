## Finishing time (lower is better) — mean ± std over 10 seeds, 20 tasks

| allocator | 3 robots | 4 robots | 5 robots | 6 robots | 7 robots | 8 robots |
|---|---|---|---|---|---|---|
| round-robin | 82.1 ± 7.8 | 64.3 ± 6.1 | 52.4 ± 8.7 | 49.8 ± 5.2 | 43.4 ± 5.9 | 42.1 ± 4.8 |
| greedy-nearest | 76.3 ± 9.2 | 65.0 ± 14.3 | 55.4 ± 13.4 | 51.4 ± 9.2 | 49.2 ± 9.8 | 40.9 ± 9.0 |
| ssi-minisum | 86.3 ± 20.8 | 67.7 ± 14.3 | 56.7 ± 12.9 | 53.7 ± 12.5 | 50.8 ± 11.8 | 46.5 ± 10.7 |
| ssi-minimax | 61.5 ± 6.4 | 46.5 ± 5.3 | 38.1 ± 3.4 | 32.8 ± 3.9 | 29.3 ± 3.6 | 26.7 ± 3.3 |

## Total distance (lower is better) — mean ± std over 10 seeds, 20 tasks

| allocator | 3 robots | 4 robots | 5 robots | 6 robots | 7 robots | 8 robots |
|---|---|---|---|---|---|---|
| round-robin | 214.1 ± 19.8 | 220.1 ± 19.4 | 215.1 ± 21.9 | 217.8 ± 22.8 | 214.5 ± 15.8 | 220.9 ± 18.3 |
| greedy-nearest | 172.8 ± 20.4 | 166.3 ± 19.1 | 158.4 ± 20.8 | 154.5 ± 19.6 | 149.5 ± 18.3 | 145.1 ± 18.2 |
| ssi-minisum | 154.9 ± 20.4 | 151.6 ± 20.8 | 147.8 ± 19.7 | 145.5 ± 19.2 | 142.5 ± 18.6 | 139.2 ± 16.3 |
| ssi-minimax | 164.4 ± 18.1 | 160.9 ± 17.6 | 155.9 ± 17.1 | 154.9 ± 18.7 | 153.7 ± 17.3 | 149.9 ± 16.4 |
