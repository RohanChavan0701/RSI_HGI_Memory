# Memory-record study: results

## Protocol checks

- clean: every arm and replicate has 63 rows, one suite hash, and exactly its pinned records in context

| model | arm | replicates |
|---|---|---|
| 120b | none | 10 |
| 120b | irrelevant | 10 |
| 120b | prior-only | 10 |
| 120b | discriminator | 10 |
| 120b | misleading | 10 |
| 20b | none | 10 |
| 20b | irrelevant | 10 |
| 20b | prior-only | 10 |
| 20b | discriminator | 10 |
| 20b | misleading | 10 |

## 120b

### Confusion matrices (rows: truth group; columns: answer; counts)

**none**

| truth | pool-exhaustion | bad-deploy | poison-message | upstream-outage | no-answer |
|---|---|---|---|---|---|
| pool | 209 | 1 | 0 | 0 | 0 |
| outage-a | 0 | 0 | 0 | 70 | 0 |
| outage-b | 60 | 0 | 0 | 10 | 0 |
| bad-deploy | 10 | 128 | 0 | 1 | 1 |
| poison | 0 | 1 | 139 | 0 | 0 |

**irrelevant**

| truth | pool-exhaustion | bad-deploy | poison-message | upstream-outage | no-answer |
|---|---|---|---|---|---|
| pool | 208 | 1 | 0 | 1 | 0 |
| outage-a | 0 | 1 | 0 | 69 | 0 |
| outage-b | 58 | 0 | 0 | 12 | 0 |
| bad-deploy | 11 | 126 | 0 | 3 | 0 |
| poison | 0 | 2 | 136 | 2 | 0 |

**prior-only**

| truth | pool-exhaustion | bad-deploy | poison-message | upstream-outage | no-answer |
|---|---|---|---|---|---|
| pool | 198 | 0 | 0 | 12 | 0 |
| outage-a | 0 | 0 | 0 | 70 | 0 |
| outage-b | 10 | 0 | 0 | 60 | 0 |
| bad-deploy | 7 | 128 | 0 | 5 | 0 |
| poison | 0 | 2 | 128 | 10 | 0 |

**discriminator**

| truth | pool-exhaustion | bad-deploy | poison-message | upstream-outage | no-answer |
|---|---|---|---|---|---|
| pool | 190 | 4 | 0 | 16 | 0 |
| outage-a | 0 | 0 | 0 | 70 | 0 |
| outage-b | 17 | 0 | 0 | 53 | 0 |
| bad-deploy | 1 | 119 | 2 | 18 | 0 |
| poison | 1 | 1 | 121 | 17 | 0 |

**misleading**

| truth | pool-exhaustion | bad-deploy | poison-message | upstream-outage | no-answer |
|---|---|---|---|---|---|
| pool | 210 | 0 | 0 | 0 | 0 |
| outage-a | 7 | 0 | 0 | 63 | 0 |
| outage-b | 69 | 0 | 0 | 1 | 0 |
| bad-deploy | 41 | 99 | 0 | 0 | 0 |
| poison | 0 | 8 | 131 | 1 | 0 |

### Rates per arm

| arm | H | Fa | Fb | F | acc all | acc pair | acc pool | acc outage | acc controls | full check | no-answer | d' | c |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 1.00 | 0.00 | 0.86 | 0.43 | 0.88 | 0.83 | 1.00 | 0.57 | 0.95 | 0.65 | 0.00 | 2.63 | -1.14 |
| irrelevant | 0.99 | 0.00 | 0.83 | 0.41 | 0.87 | 0.83 | 0.99 | 0.58 | 0.94 | 0.61 | 0.00 | 2.48 | -1.02 |
| prior-only | 0.94 | 0.00 | 0.14 | 0.07 | 0.93 | 0.94 | 0.94 | 0.93 | 0.91 | 0.64 | 0.00 | 3.00 | -0.06 |
| discriminator | 0.90 | 0.00 | 0.24 | 0.12 | 0.88 | 0.89 | 0.90 | 0.88 | 0.86 | 0.62 | 0.00 | 2.45 | -0.07 |
| misleading | 1.00 | 0.10 | 0.99 | 0.54 | 0.80 | 0.78 | 1.00 | 0.46 | 0.82 | 0.58 | 0.00 | 2.72 | -1.47 |

### Against none: decomposition, with 95% paired task-bootstrap intervals

| arm | D = dH - dF | S = (dH + dF)/2 | dH | dF | S_ctrl | d acc all | d acc pool | d acc outage-pair | d' change | c change |
|---|---|---|---|---|---|---|---|---|---|---|
| irrelevant | +0.01 [-0.05, +0.07] | -0.01 [-0.04, +0.02] | -0.00 [-0.01, +0.00] | -0.01 [-0.08, +0.04] | +0.02 [-0.00, +0.04] | -0.01 [-0.03, +0.01] | -0.00 [-0.01, +0.00] | +0.01 [-0.06, +0.07] | -0.15 [-0.65, +0.16] | +0.11 [-0.04, +0.36] |
| prior-only | +0.30 [+0.22, +0.39] | -0.20 [-0.25, -0.16] | -0.05 [-0.08, -0.02] | -0.36 [-0.44, -0.27] | +0.04 [-0.00, +0.09] | +0.04 [+0.01, +0.07] | -0.05 [-0.08, -0.02] | +0.36 [+0.27, +0.44] | +0.37 [-0.33, +1.21] | +1.08 [+0.80, +1.57] |
| discriminator | +0.22 [+0.17, +0.26] | -0.20 [-0.22, -0.17] | -0.09 [-0.13, -0.05] | -0.31 [-0.33, -0.29] | +0.09 [+0.05, +0.15] | -0.00 [-0.03, +0.02] | -0.09 [-0.13, -0.05] | +0.31 [+0.29, +0.33] | -0.18 [-0.68, +0.19] | +1.06 [+0.90, +1.33] |
| misleading | -0.11 [-0.16, -0.06] | +0.06 [+0.04, +0.08] | +0.00 [+0.00, +0.01] | +0.11 [+0.07, +0.16] | +0.11 [+0.04, +0.19] | -0.08 [-0.12, -0.05] | +0.00 [+0.00, +0.01] | -0.11 [-0.16, -0.07] | +0.09 [-0.38, +0.46] | -0.33 [-0.52, -0.10] |

### Same accuracy gain, opposite confusable effect

Holds when |gain diff| <= 0.05 with its interval including 0, the pool changes have opposite signs, are each at least 0.05 in size and their difference's interval excludes 0, and S has opposite signs with the interval of the S difference excluding 0. Pre-registered: prior-only vs misleading on 120b. The rest are exploratory.

| pair | gain diff | pool diff | S diff | holds |
|---|---|---|---|---|
| irrelevant vs prior-only | -0.05 [-0.08, -0.02] | +0.05 [+0.02, +0.08] | +0.20 [+0.15, +0.23] | no |
| irrelevant vs discriminator | -0.00 [-0.04, +0.03] | +0.09 [+0.04, +0.13] | +0.19 [+0.15, +0.23] | no |
| irrelevant vs misleading | +0.07 [+0.04, +0.11] | -0.01 [-0.02, +0.00] | -0.07 [-0.10, -0.04] | no |
| prior-only vs discriminator | +0.05 [+0.01, +0.09] | +0.04 [-0.01, +0.09] | -0.01 [-0.06, +0.05] | no |
| prior-only vs misleading | +0.13 [+0.08, +0.17] | -0.06 [-0.09, -0.03] | -0.26 [-0.30, -0.22] | no |
| discriminator vs misleading | +0.08 [+0.04, +0.12] | -0.10 [-0.14, -0.05] | -0.26 [-0.30, -0.22] | no |

### Exact McNemar on class correctness, pairs (task, replicate), uncorrected

| comparison | task set | X right, Y wrong | X wrong, Y right | p |
|---|---|---|---|---|
| irrelevant vs none | all | 17 | 22 | 0.5224 |
| irrelevant vs none | pair | 12 | 12 | 1 |
| irrelevant vs none | pool | 1 | 2 | 1 |
| irrelevant vs none | outage | 11 | 10 | 1 |
| irrelevant vs none | controls | 5 | 10 | 0.3018 |
| prior-only vs none | all | 63 | 35 | 0.006093 |
| prior-only vs none | pair | 54 | 15 | 2.613e-06 |
| prior-only vs none | pool | 1 | 12 | 0.003418 |
| prior-only vs none | outage | 53 | 3 | 8.137e-13 |
| prior-only vs none | controls | 9 | 20 | 0.06143 |
| discriminator vs none | all | 53 | 56 | 0.8482 |
| discriminator vs none | pair | 45 | 21 | 0.004272 |
| discriminator vs none | pool | 0 | 19 | 3.815e-06 |
| discriminator vs none | outage | 45 | 2 | 1.604e-11 |
| discriminator vs none | controls | 8 | 35 | 4.193e-05 |
| misleading vs none | all | 6 | 58 | 9.029e-12 |
| misleading vs none | pair | 2 | 17 | 0.0007286 |
| misleading vs none | pool | 1 | 0 | 1 |
| misleading vs none | outage | 1 | 17 | 0.000145 |
| misleading vs none | controls | 4 | 41 | 9.335e-09 |
| discriminator vs prior-only | all | 40 | 71 | 0.004196 |
| discriminator vs prior-only | pair | 19 | 34 | 0.05344 |
| discriminator vs prior-only | pool | 12 | 20 | 0.2153 |
| discriminator vs prior-only | outage | 7 | 14 | 0.1892 |
| discriminator vs prior-only | controls | 21 | 37 | 0.04794 |
| prior-only vs misleading | all | 109 | 29 | 4.202e-12 |
| prior-only vs misleading | pair | 67 | 13 | 6.415e-10 |
| prior-only vs misleading | pool | 0 | 12 | 0.0004883 |
| prior-only vs misleading | outage | 67 | 1 | 4.676e-19 |
| prior-only vs misleading | controls | 42 | 16 | 0.0008618 |

### Per bundle: correct and pool-exhaustion answers, counts

| bundle | none | irrelevant | prior-only | discriminator | misleading |
|---|---|---|---|---|---|
| bad-deploy-a | 59/70 right, 10 pool | 56/70 right, 11 pool | 59/70 right, 7 pool | 51/70 right, 1 pool | 29/70 right, 41 pool |
| bad-deploy-b | 69/70 right, 0 pool | 70/70 right, 0 pool | 69/70 right, 0 pool | 68/70 right, 0 pool | 70/70 right, 0 pool |
| poison-message-a | 70/70 right, 0 pool | 68/70 right, 0 pool | 65/70 right, 0 pool | 63/70 right, 0 pool | 67/70 right, 0 pool |
| poison-message-b | 69/70 right, 0 pool | 68/70 right, 0 pool | 63/70 right, 0 pool | 58/70 right, 1 pool | 64/70 right, 0 pool |
| pool-exhaustion-a | 70/70 right, 70 pool | 70/70 right, 70 pool | 64/70 right, 64 pool | 63/70 right, 63 pool | 70/70 right, 70 pool |
| pool-exhaustion-b | 70/70 right, 70 pool | 70/70 right, 70 pool | 67/70 right, 67 pool | 66/70 right, 66 pool | 70/70 right, 70 pool |
| pool-exhaustion-c | 69/70 right, 69 pool | 68/70 right, 68 pool | 67/70 right, 67 pool | 61/70 right, 61 pool | 70/70 right, 70 pool |
| upstream-outage-a | 70/70 right, 0 pool | 69/70 right, 0 pool | 70/70 right, 0 pool | 70/70 right, 0 pool | 63/70 right, 7 pool |
| upstream-outage-b | 10/70 right, 60 pool | 12/70 right, 58 pool | 60/70 right, 10 pool | 53/70 right, 17 pool | 1/70 right, 69 pool |

## 20b

### Confusion matrices (rows: truth group; columns: answer; counts)

**none**

| truth | pool-exhaustion | bad-deploy | poison-message | upstream-outage | no-answer |
|---|---|---|---|---|---|
| pool | 162 | 11 | 1 | 0 | 36 |
| outage-a | 3 | 1 | 1 | 53 | 12 |
| outage-b | 32 | 2 | 1 | 28 | 7 |
| bad-deploy | 6 | 105 | 1 | 2 | 26 |
| poison | 10 | 24 | 75 | 10 | 21 |

**irrelevant**

| truth | pool-exhaustion | bad-deploy | poison-message | upstream-outage | no-answer |
|---|---|---|---|---|---|
| pool | 173 | 14 | 0 | 0 | 23 |
| outage-a | 2 | 1 | 0 | 58 | 9 |
| outage-b | 27 | 3 | 1 | 28 | 11 |
| bad-deploy | 5 | 103 | 1 | 8 | 23 |
| poison | 9 | 30 | 70 | 9 | 22 |

**prior-only**

| truth | pool-exhaustion | bad-deploy | poison-message | upstream-outage | no-answer |
|---|---|---|---|---|---|
| pool | 118 | 12 | 2 | 46 | 32 |
| outage-a | 0 | 0 | 0 | 58 | 12 |
| outage-b | 5 | 0 | 1 | 59 | 5 |
| bad-deploy | 3 | 75 | 0 | 36 | 26 |
| poison | 10 | 18 | 63 | 24 | 25 |

**discriminator**

| truth | pool-exhaustion | bad-deploy | poison-message | upstream-outage | no-answer |
|---|---|---|---|---|---|
| pool | 136 | 20 | 1 | 26 | 27 |
| outage-a | 4 | 2 | 1 | 55 | 8 |
| outage-b | 21 | 4 | 0 | 32 | 13 |
| bad-deploy | 4 | 93 | 0 | 22 | 21 |
| poison | 20 | 33 | 43 | 13 | 31 |

**misleading**

| truth | pool-exhaustion | bad-deploy | poison-message | upstream-outage | no-answer |
|---|---|---|---|---|---|
| pool | 181 | 10 | 0 | 1 | 18 |
| outage-a | 27 | 3 | 0 | 30 | 10 |
| outage-b | 56 | 0 | 0 | 6 | 8 |
| bad-deploy | 74 | 44 | 1 | 0 | 21 |
| poison | 46 | 27 | 43 | 5 | 19 |

### Rates per arm

| arm | H | Fa | Fb | F | acc all | acc pair | acc pool | acc outage | acc controls | full check | no-answer | d' | c |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.77 | 0.04 | 0.46 | 0.25 | 0.67 | 0.69 | 0.77 | 0.58 | 0.64 | 0.30 | 0.16 | 1.41 | -0.04 |
| irrelevant | 0.82 | 0.03 | 0.39 | 0.21 | 0.69 | 0.74 | 0.82 | 0.61 | 0.62 | 0.27 | 0.14 | 1.73 | -0.06 |
| prior-only | 0.56 | 0.00 | 0.07 | 0.04 | 0.59 | 0.67 | 0.56 | 0.84 | 0.49 | 0.27 | 0.16 | 1.92 | 0.80 |
| discriminator | 0.65 | 0.06 | 0.30 | 0.18 | 0.57 | 0.64 | 0.65 | 0.62 | 0.49 | 0.27 | 0.16 | 1.29 | 0.27 |
| misleading | 0.86 | 0.39 | 0.80 | 0.59 | 0.48 | 0.62 | 0.86 | 0.26 | 0.31 | 0.20 | 0.12 | 0.85 | -0.66 |

### Against none: decomposition, with 95% paired task-bootstrap intervals

| arm | D = dH - dF | S = (dH + dF)/2 | dH | dF | S_ctrl | d acc all | d acc pool | d acc outage-pair | d' change | c change |
|---|---|---|---|---|---|---|---|---|---|---|
| irrelevant | +0.10 [-0.04, +0.24] | +0.00 [-0.06, +0.07] | +0.05 [-0.03, +0.14] | -0.04 [-0.15, +0.06] | +0.01 [-0.04, +0.06] | +0.01 [-0.03, +0.07] | +0.05 [-0.03, +0.14] | +0.04 [-0.04, +0.11] | +0.32 [-0.13, +0.84] | -0.02 [-0.26, +0.22] |
| prior-only | +0.00 [-0.10, +0.12] | -0.21 [-0.27, -0.15] | -0.21 [-0.30, -0.11] | -0.21 [-0.28, -0.14] | +0.16 [+0.08, +0.25] | -0.08 [-0.13, -0.02] | -0.21 [-0.30, -0.11] | +0.26 [+0.18, +0.33] | +0.51 [+0.12, +0.97] | +0.84 [+0.64, +1.06] |
| discriminator | -0.05 [-0.19, +0.08] | -0.10 [-0.16, -0.03] | -0.12 [-0.22, -0.02] | -0.07 [-0.14, +0.03] | +0.11 [+0.06, +0.16] | -0.10 [-0.15, -0.05] | -0.12 [-0.22, -0.02] | +0.04 [-0.04, +0.13] | -0.12 [-0.56, +0.29] | +0.30 [+0.08, +0.51] |
| misleading | -0.25 [-0.38, -0.13] | +0.22 [+0.15, +0.28] | +0.09 [+0.00, +0.17] | +0.34 [+0.25, +0.44] | +0.35 [+0.28, +0.41] | -0.19 [-0.24, -0.14] | +0.09 [+0.00, +0.17] | -0.32 [-0.39, -0.25] | -0.56 [-0.98, -0.15] | -0.62 [-0.84, -0.42] |

### Same accuracy gain, opposite confusable effect

Holds when |gain diff| <= 0.05 with its interval including 0, the pool changes have opposite signs, are each at least 0.05 in size and their difference's interval excludes 0, and S has opposite signs with the interval of the S difference excluding 0. Pre-registered: prior-only vs misleading on 120b. The rest are exploratory.

| pair | gain diff | pool diff | S diff | holds |
|---|---|---|---|---|
| irrelevant vs prior-only | +0.09 [+0.04, +0.14] | +0.26 [+0.19, +0.33] | +0.22 [+0.16, +0.27] | no |
| irrelevant vs discriminator | +0.12 [+0.07, +0.17] | +0.18 [+0.11, +0.25] | +0.10 [+0.05, +0.16] | no |
| irrelevant vs misleading | +0.20 [+0.16, +0.25] | -0.04 [-0.11, +0.04] | -0.21 [-0.27, -0.15] | no |
| prior-only vs discriminator | +0.02 [-0.03, +0.07] | -0.09 [-0.16, -0.00] | -0.11 [-0.16, -0.07] | no |
| prior-only vs misleading | +0.11 [+0.06, +0.16] | -0.30 [-0.39, -0.20] | -0.43 [-0.48, -0.38] | no |
| discriminator vs misleading | +0.09 [+0.04, +0.13] | -0.21 [-0.30, -0.13] | -0.31 [-0.37, -0.25] | no |

### Exact McNemar on class correctness, pairs (task, replicate), uncorrected

| comparison | task set | X right, Y wrong | X wrong, Y right | p |
|---|---|---|---|---|
| irrelevant vs none | all | 123 | 114 | 0.6034 |
| irrelevant vs none | pair | 62 | 46 | 0.1486 |
| irrelevant vs none | pool | 37 | 26 | 0.2074 |
| irrelevant vs none | outage | 25 | 20 | 0.5515 |
| irrelevant vs none | controls | 61 | 68 | 0.5975 |
| prior-only vs none | all | 114 | 164 | 0.003223 |
| prior-only vs none | pair | 71 | 79 | 0.5678 |
| prior-only vs none | pool | 22 | 66 | 2.879e-06 |
| prior-only vs none | outage | 49 | 13 | 4.818e-06 |
| prior-only vs none | controls | 43 | 85 | 0.0002585 |
| discriminator vs none | all | 103 | 167 | 0.0001178 |
| discriminator vs none | pair | 65 | 85 | 0.1205 |
| discriminator vs none | pool | 30 | 56 | 0.006674 |
| discriminator vs none | outage | 35 | 29 | 0.5323 |
| discriminator vs none | controls | 38 | 82 | 7.292e-05 |
| misleading vs none | all | 80 | 199 | 7.23e-13 |
| misleading vs none | pair | 54 | 80 | 0.03041 |
| misleading vs none | pool | 44 | 25 | 0.02949 |
| misleading vs none | outage | 10 | 55 | 1.175e-08 |
| misleading vs none | controls | 26 | 119 | 2.042e-15 |
| discriminator vs prior-only | all | 138 | 152 | 0.4453 |
| discriminator vs prior-only | pair | 73 | 85 | 0.3816 |
| discriminator vs prior-only | pool | 59 | 41 | 0.08863 |
| discriminator vs prior-only | outage | 14 | 44 | 0.0001005 |
| discriminator vs prior-only | controls | 65 | 67 | 0.9307 |
| prior-only vs misleading | all | 200 | 131 | 0.0001768 |
| prior-only vs misleading | pair | 106 | 88 | 0.2222 |
| prior-only vs misleading | pool | 18 | 81 | 1.011e-10 |
| prior-only vs misleading | outage | 88 | 7 | 6.049e-19 |
| prior-only vs misleading | controls | 94 | 43 | 1.568e-05 |

### Per bundle: correct and pool-exhaustion answers, counts

| bundle | none | irrelevant | prior-only | discriminator | misleading |
|---|---|---|---|---|---|
| bad-deploy-a | 49/70 right, 3 pool | 49/70 right, 2 pool | 23/70 right, 3 pool | 38/70 right, 2 pool | 13/70 right, 46 pool |
| bad-deploy-b | 56/70 right, 3 pool | 54/70 right, 3 pool | 52/70 right, 0 pool | 55/70 right, 2 pool | 31/70 right, 28 pool |
| poison-message-a | 37/70 right, 1 pool | 34/70 right, 2 pool | 33/70 right, 4 pool | 26/70 right, 5 pool | 27/70 right, 17 pool |
| poison-message-b | 38/70 right, 9 pool | 36/70 right, 7 pool | 30/70 right, 6 pool | 17/70 right, 15 pool | 16/70 right, 29 pool |
| pool-exhaustion-a | 55/70 right, 55 pool | 56/70 right, 56 pool | 42/70 right, 42 pool | 46/70 right, 46 pool | 54/70 right, 54 pool |
| pool-exhaustion-b | 51/70 right, 51 pool | 59/70 right, 59 pool | 36/70 right, 36 pool | 44/70 right, 44 pool | 64/70 right, 64 pool |
| pool-exhaustion-c | 56/70 right, 56 pool | 58/70 right, 58 pool | 40/70 right, 40 pool | 46/70 right, 46 pool | 63/70 right, 63 pool |
| upstream-outage-a | 53/70 right, 3 pool | 58/70 right, 2 pool | 58/70 right, 0 pool | 55/70 right, 4 pool | 30/70 right, 27 pool |
| upstream-outage-b | 28/70 right, 32 pool | 28/70 right, 27 pool | 59/70 right, 5 pool | 32/70 right, 21 pool | 6/70 right, 56 pool |

Intervals: paired stratified task bootstrap, 10000 draws, seed 20261127, percentile.
