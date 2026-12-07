---
title: 'MSc thesis: explainable deep learning for process monitoring'
pitch: While a loan application is still open, predict its next step, how long it has left and how it will end. An LSTM and a Transformer compared under identical conditions, explained with attention and SHAP, and checked for leakage that was inflating published benchmarks.
tier: featured
order: 0.5
year: 2026
kind: MSc thesis · Deep learning & process mining
stack: [Python, PyTorch, SHAP, pandas, PM4Py, scikit-learn, Gradio, Docker]
cover: ../../../assets/projects/thesis-ppm/results_by_prefix_length_en.png
coverAlt: Results by prefix length on BPIC 2012 and BPIC 2017. For next activity, remaining time and outcome, the LSTM and Transformer lines almost overlap and sit well above the dashed baseline; remaining-time error falls as more of the case has been seen.
metrics:
  - { value: '80–86%', label: 'next-activity accuracy on the two logs' }
  - { value: '7–8 days', label: 'mean error on the remaining time, with calibrated intervals' }
  - { value: '0.75 / 0.68', label: 'outcome ROC AUC on BPIC 2012 / 2017' }
  - { value: '2', label: 'leaks found in widely used public benchmarks' }
sources:
  [
    thesis/chapters/00_abstract.tex,
    thesis/chapters/08_conclusions.tex,
    thesis/chapters/04_implementation.tex,
    README.md,
  ]
book:
  src: en
  alt: { src: it, label: 'Italian PDF (submitted)' }
  chapters:
    - { title: 'Abstract', page: 2 }
    - { title: 'Contents', page: 3 }
    - { title: '1 · Introduction', page: 10 }
    - { title: '2 · Background', page: 14 }
    - { title: '3 · Design', page: 27 }
    - { title: '4 · Implementation', page: 37 }
    - { title: '5 · Experiments: predictive models', page: 53 }
    - { title: '6 · Explainability and synthetic data', page: 69 }
    - { title: '7 · Reflections', page: 83 }
    - { title: '8 · Conclusions and future work', page: 90 }
    - { title: 'Bibliography', page: 93 }
---

## Problem

Every case of a business process (a loan application, an insurance claim, an order) leaves a trail of timestamped events in an information system. _Predictive process monitoring_ uses those event logs to say, while a case is still running, what will happen next. The literature is full of deep-learning results on public logs, but the comparisons are often between models trained under different conditions, the differences are rarely tested against the noise of retraining, and few papers ask whether the models learned something they shouldn't have.

The thesis asks four questions on the loan-application logs of the BPI Challenges 2012 and 2017 (13,087 and 31,509 cases):

1. Does an attention-based network beat a recurrent one?
2. How much of a running case's future can actually be predicted?
3. Do attention weights and SHAP attributions agree on _why_?
4. Can synthetic data help with rare outcomes?

## What I built

A reproducible Python pipeline, from the raw XES logs to an interactive front-end:

- **Three tasks on every prefix** of a case: next activity (classification), remaining time (regression, plus a quantile variant for prediction intervals) and final outcome: approved, cancelled or declined.
- **LSTM vs Transformer under identical conditions**: same inputs (activity and resource embeddings, time and calendar features, case attributes), same heads, same training loop and early stopping. Only the sequence encoder changes.
- **Two kinds of uncertainty measured.** A bootstrap over _cases_ (not prefixes, which are correlated) and McNemar's test for the test-set variability, and three training seeds for the variability of training. A difference counts only if it survives both.
- **Explainability** with the Transformer's attention weights and SHAP (expected gradients, since `DeepExplainer` doesn't support LSTM or multi-head attention layers), compared event by event.
- **Synthetic cases** from a discovered Markov model and from a conditional neural generator, evaluated for realism and as a way to rebalance rare outcomes.
- **A leakage screen** that checks, for every feature, whether its value could be known at the moment of the prediction.
- **A Gradio front-end in Docker**: pick a test case, slide the number of events seen, and compare the two models' predictions and explanations with what really happened.

![The front-end on a BPIC 2012 case after 5 events: the trace of the case on the left, and LSTM and Transformer predictions for next activity, remaining time and outcome next to the true values, with bar charts of the predicted probabilities.](../../../assets/projects/thesis-ppm/frontend_case.png)

## Results

- **RQ1: no winner.** The two architectures are practically equivalent on every task. Differences that look significant for one pair of models are as large as the gap between two seeds of the same architecture, and they change sign when retrained. The Transformer is never consistently better; it trains faster and its weights can be inspected.
- **RQ2: it depends on how far ahead you look.** The next activity is largely predictable (80–86% accuracy). The remaining time has a mean error of 7–8 days, well below the baseline, and the quantile model gives 80% intervals with good calibration. The outcome is only partly predictable (ROC AUC 0.75 and 0.68), and richer features or rebalancing move errors between classes without reducing them. The limit is in the log, not in the models.
- **RQ3: they agree on what matters, not on where.** Both point to the sequence of activities, but SHAP concentrates on the latest events while attention spreads across the prefix (rank correlation 0.2–0.5).
- **RQ4: synthetic data didn't help.** Balancing classes at the case level unbalances the prefixes the models actually train on, and a generator learned from the training cases cannot add information those cases don't contain.

![Share of importance by position in the prefix on BPIC 2012 and 2017, for the three tasks. SHAP for both models rises sharply on the last events, while the Transformer's attention stays nearly flat across positions.](../../../assets/projects/thesis-ppm/shap_vs_attention_by_position_en.png)

### The explanations found two leaks

The most useful result wasn't a metric. In BPIC 2017, SHAP put 67% of the outcome importance on a single attribute, `CreditScore`. Digging in: it is written on the offer event but is above zero only for offers that will later be accepted (15,256 of 15,260). It encodes the future, and with it the outcome macro-F1 had reached 0.60. A screen built from that case then found events logged in the same system transaction as the outcome (same timestamp, arbitrary order), which revealed the outcome in 3.8% and 4.1% of the prefixes. Both leaks affect widely used benchmarks; the thesis documents and quantifies them.

![Remaining-time prediction intervals by prefix length: the median width of the 80% interval shrinks from about 28 to under 10 days as the case progresses, while the empirical coverage stays close to 0.80 on both logs.](../../../assets/projects/thesis-ppm/rt_quantile_intervals_en.png)

## Limits

One process family (loan applications from a Dutch bank), two logs. The outcome ceiling probably needs information that isn't in the log, like customer data or the content of communications. The temporal split shows drift over time, so a deployed model would need monitoring and retraining. The explanations weren't tested with real process analysts.

## Context

Master's thesis in Computer Engineering (Data Engineering & Analytics) at the University of Modena and Reggio Emilia, supervised by Prof. Franco Francia, academic year 2025/2026. I completed the degree in December 2026, eight months ahead of schedule, while working at OT Consulting. The officially submitted version is in Italian; the book below is the English edition of the same text.
