# ECO346-A4-FA24-BED-039
# ECO346 Assignment 4: Food insecurity in Pakistan's districts (PSLM 2019-20)

**Registration number:** FA24-BED-039  
**Section:** A  
**Language:** Python (Google Colab)  
**Focus district:** k = 39, D. G. Khan (dist_code 207)

All data are read directly from the course repository:
`https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/`

A household is food insecure if `fies_raw >= 4`. Households with a missing `fies_raw` are excluded from every share. Shares are survey-weighted using `hhweight`. All maps use the Equal Earth projection (EPSG:8857).

## Repository structure
- `code/a4_analysis.py`: full analysis
- `figures/`: all figures (SVG) and `district_results.csv`
- `README.md`: written answers

---

## Question 1: District shares and the join

- Households in the file: **19,556** (18,939 with a valid `fies_raw`)
- Districts: **126**
- Map units receiving a value: **126 of 133**
- Districts with fewer than 50 households: **7**

| District | Households |
|---|---|
| Awaran | 46 |
| Duki | 37 |
| Gwadar | 49 |
| Kohlu | 44 |
| Lasbela | 43 |
| Shaheed Sikandar Abad | 37 |
| Sherani | 26 |



## Question 2: Two classifications, two stories

Break values (upper bound of each class, % of food-insecure households; minimum = 0.7):

| Class | Quantile | Fisher-Jenks |
|---|---|---|
| 1 | 6.4 | 7.5 |
| 2 | 9.7 | 14.8 |
| 3 | 14.3 | 23.0 |
| 4 | 21.1 | 32.0 |
| 5 | 58.8 | 58.8 |

Districts per class: Quantile 26 / 25 / 25 / 25 / 25, Fisher-Jenks 34 / 44 / 31 / 12 / 5.

![Q2 maps](figures/q2_quantile_vs_jenks.svg)

**Why the maps look different, and which one to publish :**

Quantiles force equal counts per class (26/25/25/25/25), grouping 21.1%–58.8% together in the top tier, whereas Fisher-Jenks finds natural breaks with uneven sizes (34/44/31/12/5) and isolates only 5 districts above 32.0%. Publish Fisher-Jenks for readers targeting severe food insecurity, while noting Awaran’s 58.8% rests on just 46 households.

---

## Question 3: Province against district

Weighted provincial shares (Islamabad grouped with Punjab):

| Province | Food-insecure households (%) |
|---|---|
| Khyber Pakhtunkhwa | 9.0 |
| Punjab (incl. Islamabad) | 12.7 |
| Sindh | 13.8 |
| Balochistan | 20.9 |

![Q3 maps](figures/q3_province_vs_district.svg)

**What the province map hides:**

Provincial averages erase within-province extremes. Balochistan averages 20.9%, yet Barkhan hits 49.9% (64 households) and Qilla Saifullah 3.2%. Punjab averages 12.7%, masking Layyah’s 41.0% (80 households, +28.3 points above average) and Gujrat’s 2.0%, making Punjab falsely look uniformly moderate.

---

## Question 4: Focus district (D. G. Khan)

- Food-insecurity share: **20.6%**
- Households: **190**
- Class (1 = lowest): quantile **4**, Fisher-Jenks **3**

**Is the estimate reliable enough to be coloured like every other district? :**

D. G. Khan’s 20.6% estimate uses 190 households—well above 50—so colouring it is reasonable. Still, its approximate 95% interval (15.3%–27.1%) crosses class thresholds (Quantile class 4: 14.3–21.1; Jenks class 3: 14.8–23.0). Report margins of error, sample sizes, and threshold sensitivity.
---

## Question 5: Critique and redesign

**Three weaknesses of the quantile map (Chapter 7 checklist):**

1. [classification weakness]
2. [sample-size weakness]
3. [your own third weakness]

**Redesigned figure:** 95% confidence-interval plot of every district's share, hollow markers for districts with fewer than 50 households.

![Q5 redesign](figures/q5_redesign_ci_plot.svg)

**What the redesign reveals that the original hides, and what it gives up :**
A confidence interval plot reveals wide uncertainty (median width 11.8 points, max 36.6), especially for small-sample hollow markers like Awaran, and heavy overlap that makes rankings and classes unstable—showing many apparent map differences could be noise. However, it drops geography and spatial clustering, requires more effort to scan 126 rows, and relies on approximate Wilson intervals ignoring clustering, so true uncertainty may be even wider.

---

*Note: confidence intervals are approximate (Wilson interval using the effective sample size from the survey weights). They ignore clustering, so the true intervals are wider.*
