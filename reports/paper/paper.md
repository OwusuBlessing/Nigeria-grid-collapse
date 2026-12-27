---
title: "Are Nigeria's national grid collapses random? A point-process analysis, 2013–2026"
subtitle: "Working paper, not peer reviewed"
author: "Owusu Samuel Blessing"
date: "December 2026"
abstract: |
  Nigeria's national grid collapses often enough that closely spaced failures are widely
  read as a sign that one collapse leads to the next. We test that reading. We combine
  monthly counts published by the Nigerian Electricity Regulatory Commission (NERC) for
  2013–2025 (151 collapses) with the exact dates of all 26 collapses that NERC counts
  from January 2021 to June 2026, and with media reports for the same period. Monthly
  counts for 2013–2020 are more bunched than chance allows, even when each year has its
  own rate. For the dated collapses, however, a Poisson process with a constant rate of
  4.7 collapses a year is preferred by AIC to models with a changing rate, with
  self-excitation (a Hawkes process), or with both. The conclusion depends on what is
  counted. Adding five events that the grid operator disputes changes nothing, but adding
  three failures that happened while the grid was still being restored makes the
  self-exciting model better (p = 0.002). Such failures follow a collapse by definition, so
  they suggest a grid that is fragile during restoration, not a lasting rise in risk after
  it has recovered. With 26 events, weak triggering cannot be ruled out.
bibliography: references.bib
csl: apa.csl
link-citations: true
---

# Introduction

When Nigeria's national grid was reported to have collapsed three times within a week in
October 2024 [@premiumtimes2025], it was natural to assume that the failures were connected. They may have been. But events that
happen independently, at a steady average rate, also arrive in clumps, and a few close
pairs are expected by chance alone. Whether collapses are linked matters in practice: if
each one raises the risk of another, the days after a collapse call for special
precautions, whereas if risk is steady, effort is better spent on lowering it throughout.

Three explanations could account for closely spaced collapses:

1. **Chance.** The risk is the same every day.
2. **Changing risk.** Some periods are worse than others, for example because of gas
   shortages, but collapses do not affect one another.
3. **Triggering.** Each collapse temporarily raises the risk of the next.

The second and third are easily confused, because both produce clusters. This paper
compares all three, and asks whether the answer depends on whose list of collapses is
used, since official and media counts disagree.

Series of blackouts have been studied as the output of a complex system operating near
its limits [@dobson2007], and point processes in which failures raise short-term risk
have been used to predict failures in New York City's underground electrical network
[@ertekin2015]. Work on Nigeria has forecast collapse counts with time-series models
[@nwafor2022]. We are not aware of an earlier study that tests whether Nigerian
collapses trigger one another, although our literature search was not systematic.

# Data

## Official records

NERC's annual reports contain a table of total and partial collapses in each month. A
total collapse is a nationwide blackout; a partial collapse is the failure of a section
of the grid. We use the table for 2013–2025 [@nerc2025annual], which records 151
collapses (Figure 1). From 2021, NERC's quarterly reports also give the date of nearly
every collapse, and often its time [for example, @nerc2024q4]. They date 25 collapses
between January 2021 and June 2026. NERC's monthly table counts one more, in September
2022, whose date we take from media reports quoting the grid operator. The 26 dates match
NERC's counts in every period.

![Collapses recorded by NERC in each year, 2013–2025.](../figures/yearly_counts.png)

## Media reports

We collected 51 entries from media reports of the same period, including statements that
deny a collapse. An event that NERC does not date is included only if at least two
publishers report it. This adds eight events that NERC does not count:

- **Five disputed events** (5 August and 22 October 2024; 11 January, 12 February and
  7 March 2025). The Transmission Company of Nigeria (TCN) attributed each to line faults
  or denied that the grid had collapsed.
- **Three failed restarts** (8 April 2022, 14 September 2023 and 15 October 2024). In each,
  the grid failed again while it was being restored from a collapse that NERC does count
  [@nairametrics2022; @energyfocus2023; @thisday2024].

These events explain the widely reported figure of 12 collapses in 2024
[@premiumtimes2025], against NERC's nine [@nerc2025annual]: the media count adds two
disputed events and one failed restart.

Our main analysis uses NERC's 26 collapses. A failure before the grid is fully restored is
treated as part of the original collapse, because counting it separately builds in some of
the clustering under test. Where NERC gives no restoration time, we allow 24 hours. We set
the rule on failed restarts before fitting any model, but identified the 2022 and 2023
cases afterwards. We then repeat the analysis with these events included.

![Dated collapses counted by NERC, January 2021 to June 2026. Raised dots mark collapses
within a week of the previous one.](../figures/timeline.png)

# Methods

## Bunching in monthly counts

For a constant-rate Poisson process, the variance of the counts is about equal to their
mean. We measure departures from this with the index of dispersion [@fisher1950],
adjusted for the length of each month. A value near 1 is consistent with chance, and
larger values indicate bunching. We obtain p-values from 20,000 simulated data sets that
keep the total number of collapses fixed. A second version keeps the total of *each year*
fixed, and so tests for bunching that remains after allowing for good and bad years.

## Models for dated collapses

Let $t_1 < t_2 < \dots$ be the collapse times in days. All our models are special cases
of a Hawkes process [@hawkes1971], in which the collapse rate at time $t$ is

$$ \lambda(t) = \mu(t) + \sum_{t_i < t} \alpha \beta e^{-\beta (t - t_i)}. $$

Here $\mu(t)$ is the baseline rate, $\alpha$ is the average number of further collapses
that each collapse directly triggers, and $1/\beta$ is the average delay before a
triggered collapse. Setting $\alpha = 0$ gives a Poisson process. The baseline is either
constant or takes a separate value in each calendar year, which gives four models.

We estimate the parameters by maximising the log-likelihood over the study period
$[0, T]$,

$$ \log L = \sum_i \log \lambda(t_i) - \int_0^T \lambda(t)\, dt, $$

with $\alpha$ limited to at most 0.99 and the average delay to between half a day and
90 days. A collapse with no reported time is placed at noon.

## Comparison and checks

We compare the models by Akaike's information criterion [AIC, @akaike1974], where lower
is better. We also test directly whether adding triggering improves the fit. The usual
chi-squared reference does not apply, because $\alpha = 0$ lies on the edge of its range
[@selfliang1987] and $\beta$ has no meaning there [@davies1987]. We therefore compare the
improvement with that seen in data simulated from the fitted Poisson model (2,000 data
sets, or 1,000 for the yearly baseline).

We check the fitted models with time-rescaled residuals [@ogata1988]. As a further check
that does not rely on any of the four models, we shuffle collapses at random within
windows of 30, 60 or 90 days, which preserves slow changes in risk but breaks any link
between neighbouring collapses.

## Can 26 collapses give an answer?

Before fitting the real data, we applied the method to simulated collapses with known
parameters, using 500 data sets of about 26 events for each scenario and an average delay
of five days (Table 1). Moderate triggering ($\alpha = 0.4$) is detected in 94% of data
sets, but weak triggering ($\alpha = 0.2$) in only 66%. Changing risk can also be
mistaken for triggering: when risk varies in 60-day spells, triggering is wrongly detected
in 37% of data sets, and a separate rate for each year does little to prevent this. A
positive result would therefore need cautious interpretation.

| Simulated situation | True $\alpha$ | Detected, constant baseline | Detected, yearly baseline | Median estimate of $\alpha$ |
|:-----------------------------|------:|--------:|--------:|--------:|
| No triggering | 0.0 | 5% | 5% | 0.03 |
| Weak triggering | 0.2 | 66% | 57% | 0.19 |
| Moderate triggering | 0.4 | 94% | 90% | 0.38 |
| Strong triggering | 0.6 | 97% | 94% | 0.55 |
| Risk varies by year, no triggering | 0.0 | 22% | 7% | 0.13 |
| Risk varies in 60-day spells, no triggering | 0.0 | 37% | 32% | 0.16 |

: Performance on **simulated** data. "Detected" is the share of data sets in which adding
triggering was significant at the 5% level. The estimate of $\alpha$ is from the model
with a constant baseline.

# Results

## Monthly counts, 2013–2025

Over the whole period, the counts are far more bunched than a constant rate allows
(index 1.98, p < 0.001). Much of this reflects differences between years, from 28
collapses in 2016 to two in 2025. Some bunching remains when each year has its own rate
(index 1.31, p = 0.006).

The bunching is found in 2013–2020 (index 1.53 with yearly rates, p = 0.001) but not in
2021–2025 (index 0.97, p = 0.52). This does not establish that the grid's behaviour
changed. There were 127 collapses in the earlier period and only 24 in the later one, and
when the earlier data are thinned to the later rate, the same test detects their bunching
only 28% of the time.

## Dated collapses, 2021–2026

The model with a constant rate and no triggering has the lowest AIC (Table 2). Its rate is
4.7 collapses a year. With a constant baseline, the estimated $\alpha$ is 0.09, with a 90%
simulation range of 0 to 0.33, and the improvement from adding triggering is no larger
than chance often produces (p = 0.19). The same is true with a yearly baseline
(p = 0.17).

| Model | Parameters | Log-likelihood | AIC | AIC above best | $\alpha$ |
|:-------------------------|-----------:|---------------:|-------:|---------------:|-----:|
| Constant Poisson | 1 | −139.0 | 280.0 | 0.0 | – |
| Hawkes, constant baseline | 3 | −138.3 | 282.6 | 2.6 | 0.09 |
| Poisson, yearly baseline | 6 | −135.9 | 283.8 | 3.8 | – |
| Hawkes, yearly baseline | 8 | −135.5 | 287.0 | 7.0 | 0.07 |

: The four models fitted to NERC's 26 dated collapses.

Five of the 25 gaps between collapses are five days or shorter, which is more than the one
or two expected at a constant rate (Figure 3). We noticed this by looking at
the data, so it should not be read as a separate test. The shuffling check finds no significant
excess of close pairs (p = 0.20, 0.15 and 0.14 for windows of 30, 60 and 90 days), and
the residuals of the constant Poisson model show no significant misfit (p = 0.41).

![Distribution of the gaps between NERC's dated collapses, compared with that expected at a
constant rate.](../figures/gaps.png)

## Does the source matter?

It does, for one specific reason (Table 3). Adding the five disputed events leaves the
constant Poisson model preferred. Adding the three failed restarts reverses the result:
the Hawkes model is then better by 7.5 AIC units than the constant Poisson model, with
$\alpha$ = 0.21 and an average delay of 1.9 days. Restricting the analysis to total
collapses does not change the main result.

| Events included | Number | Preferred model | $\alpha$ | p-value |
|:-----------------------------|-------:|:-------------------------|-----:|--------:|
| NERC, total collapses only | 16 | Constant Poisson | 0.06 | 0.27 |
| **NERC (main analysis)** | 26 | Constant Poisson | 0.09 | 0.19 |
| NERC and disputed events | 31 | Constant Poisson | 0.22 | 0.21 |
| NERC and failed restarts | 29 | Hawkes, constant baseline | 0.21 | 0.002 |
| All reported events | 34 | Hawkes, constant baseline | 0.19 | 0.002 |

: Results under different definitions of a collapse. Estimates of $\alpha$ are from the
Hawkes model with a constant baseline, and p-values test whether triggering improves on a
constant rate. AIC values cannot be compared between rows, because
the data differ.

# Discussion

On NERC's definition, the collapses since 2021 are consistent with chance at a steady
rate. The close pairs that attract attention are not, on their own, good evidence that
one collapse leads to another.

The result for failed restarts needs care. A failed restart always follows closely on a
collapse, so including such events partly guarantees that triggering will be found. What
they show is narrower and more practical: **the grid appears fragile while it is being
restored.** We find no clear evidence that the risk stays raised once restoration is
complete. If that is right, protecting the restoration process deserves particular
attention, while reducing the frequency of collapses depends mainly on lowering the
everyday risk.

The disagreement between official and media counts is therefore more than a dispute over
labels. Most of the media's additional events make no difference to the conclusion; the
three that do are the ones that raise the question of when a collapse is over. Public
records would be more useful if they reported failed restarts separately and always gave
the time of full restoration.

## Limitations

- **Few events.** Twenty-six collapses are enough to detect moderate triggering but not
  weak triggering. Failing to find triggering does not show that there is none.
- **Missing dates.** We could not find dates for most of the 127 collapses in 2013–2020,
  the period in which counts are bunched. Monthly counts cannot separate triggering from
  changing risk.
- **Uncertain failed restarts.** The operator described the event of 14 September 2023 as
  a setback and not a collapse, its time is unknown, and we infer from one newspaper's
  count that it was treated as a collapse. Reports of the event on 8 April 2022 disagree
  on its time, and NERC's account has restoration starting only after one of the times
  given.
- **Incomplete media search.** Reports were collected by hand. Some events, including
  other failed restarts, may have been missed.
- **Inconsistent official records.** NERC's quarterly and annual reports disagree on
  whether some collapses were total or partial. We use the quarterly reports for the
  dated collapses.
- **Recent events.** The study ends in June 2026, the last quarter NERC had published. It
  leaves out two collapses reported on 16 and 17 December 2026.

# Conclusion

Nigeria's grid collapses were not random at a constant rate over 2013–2025 as a whole, and
in 2013–2020 they were bunched even within years. For the collapses with known dates, from
2021 to June 2026, a constant rate is enough to explain NERC's record. Evidence of
triggering appears only when failures during restoration are counted as new collapses. The
question "are the collapses random?" cannot be answered without first saying what counts as
a collapse.

# Data and code {.unnumbered}

The data, with a source link for every record, and the code that produces every result are
available at <https://github.com/OwusuBlessing/Nigeria-grid-collapse>.

# References {.unnumbered}

::: {#refs}
:::
