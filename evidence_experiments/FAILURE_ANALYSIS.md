
# CiteMD — Failure Analysis

## 1. Overview

This analysis examines why our evidence-based medical claim verification system makes incorrect predictions. Rather than repeating the evaluation results, we investigate specific claims to understand where failures occur and how they affect the final answer.

We identify four main failure patterns:

1. **Retrieval failures:** The model does not receive the evidence needed to evaluate a claim.
2. **Evidence interpretation and aggregation failures:** The model receives relevant passages but struggles to interpret or combine them correctly.
3. **Sensitivity to noisy evidence:** Adding more passages changes the model's judgment, even when the original evidence remains available.
4. **NLI evidence-checking failures:** The checker sometimes rejects correct predictions or retains incorrect ones.

We compare model predictions against reference labels derived from HealthVer annotations. These labels describe the available annotated evidence rather than independently established medical truth.

For standard RAG, the reference label is derived from all annotated passages associated with a claim. For the controlled noise experiments, the reference is based on the selected evidence bundle. These two evaluation settings therefore measure somewhat different tasks.

The cases below illustrate different failure mechanisms. We also connect them to broader experimental results where possible.

---

## 2. Pattern 1: Retrieval Failures

### Case C0041 — Missing evidence under BM25

**Claim:** "Covid-19 kills also young people."

**HealthVer reference:** Supported

| Condition | Qwen prediction | Observation |
|---|---|---|
| BM25 top-5 | Insufficient | No annotated passage appears among the top five |
| Dense top-5 | Supported | Retrieves P0455, reporting COVID-19 mortality among people aged 30–39 |
| Original annotated evidence | Supported | Receives the original annotated passages |
| No evidence | Supported | Receives only the claim |

#### Analysis

BM25 retrieved passages about COVID-19 and younger populations, but its top-five results did not contain the directly relevant mortality evidence found by dense retrieval.

Consequently, Qwen predicted Insufficient Evidence.

Dense retrieval included passage P0455, which reported a nonzero COVID-19 mortality rate among people aged 30–39. This passage directly addressed the claim, and Qwen predicted Supported.

This example illustrates how the evidence selected by the retriever can influence the final prediction.

However, Qwen also predicted Supported without any evidence. Therefore, we cannot conclude that dense retrieval was necessary for the correct answer. We can only establish that it provided more direct supporting evidence than BM25.

#### Broader pattern

Across 230 claims, BM25 retrieved no annotated passage in the top five for **118 claims**, compared with **92 claims** for dense retrieval.

These counts measure the recovery of annotated passages. They do not necessarily mean all other retrieved passages were irrelevant, because unannotated passages may also contain useful information.

#### Finding

Retrieval quality can influence the model's final judgment by changing which evidence is available.

However, retrieving more relevant evidence does not guarantee a correct prediction, because the model must still interpret that evidence accurately.

---

## 3. Pattern 2: Evidence Interpretation and Aggregation Failures

### Case C0069 — Failure to recognize conflicting evidence

**Claim:** "Hydroxychloroquine is an Effective Treatment for COVID-19."

**HealthVer reference:** Conflicting

| Condition | Qwen prediction |
|---|---|
| BM25 top-5 | Refuted |
| Dense top-5 | Refuted |
| Original annotated evidence | Conflicting |

#### Analysis

Dense retrieval returned passages discussing different findings about hydroxychloroquine.

For example:

- **P0722** reported increased mortality associated with hydroxychloroquine use.
- **P0154** discussed a reported reduction in viral load.
- **P0564** discussed a claimed benefit involving chloroquine.

These passages point toward different treatment findings, but Qwen's final dense-RAG prediction was Refuted.

Its response emphasized negative evidence rather than representing both sides.

When given all the original annotated evidence, Qwen predicted Conflicting.

This suggests two possible contributors to the failure.

First, the retrieved passages may not fully represent the evidence associated with the claim.

Second, even when different findings are present, the model may emphasize one side instead of recognizing the disagreement.

The passages also discuss different outcomes, such as viral load and mortality, and sometimes different drugs. They should therefore not automatically be treated as direct scientific contradictions.

We cannot determine exactly how much each factor contributed from this example alone.

#### Broader pattern

The separate 1S1R experiment provides stronger evidence of difficulty handling conflicting annotations.

In this experiment, each of 70 claims was paired with one annotated supporting passage and one annotated refuting passage.

The expected combined label was Conflicting.

Qwen predicted Conflicting for only **5 of 70 claims (7.14%)**.

This suggests that recognizing conflicting evidence remains difficult even when the input explicitly contains passages annotated on opposing sides.

#### Finding

Retrieving evidence from both sides does not guarantee that the model will recognize a conflict.

The system must not only identify relevant evidence but also preserve and combine the different relationships between that evidence and the claim.

### Case C0092 — Retrieved passages do not answer the exact claim

**Claim:** "N95 masks are better than clothe masks."

**HealthVer reference:** Conflicting

| Condition | Qwen prediction |
|---|---|
| No evidence | Supported |
| BM25 top-5 | Insufficient |
| Dense top-5 | Insufficient |
| Original annotated evidence | Conflicting |

#### Analysis

Dense retrieval returned passages discussing N95 respirators and surgical or medical masks.

For example:

- **P0635** discussed the lack of direct high-quality evidence comparing N95 respirators with surgical masks.
- **P0229** reported respiratory infection outcomes for N95 respirators compared with surgical masks.
- **P0325** discussed N95 respirators versus surgical masks in healthcare settings.

However, the original claim specifically compares N95 masks with **cloth masks**.

Although the retrieved passages concern a closely related topic, they do not directly establish the comparison made in the claim.

Qwen predicted Insufficient Evidence.

This disagreed with the dataset's Conflicting reference label, but the model's response is understandable given the evidence it received.

When provided with the original annotated evidence, Qwen predicted Conflicting. However, several of those passages also discuss comparisons other than N95 versus cloth masks.

This introduces a possible annotation-scope issue: passages may be relevant to the general topic without directly supporting or refuting the precise wording of the claim.

#### Finding

Topical relevance is not equivalent to sufficient evidence.

A passage may mention the correct treatment, intervention, or medical topic but fail to address the exact population, comparison, or outcome in the claim.

This example also demonstrates why disagreement with a benchmark label does not automatically indicate incorrect reasoning.

### Case C0136 / P0042 — A potentially defensible Neutral prediction

**Claim:** The most effective way to protect against the new coronavirus is by frequently cleaning hands with alcohol-based sanitizer.

**Evidence passage:** P0042

| Item | Result |
|---|---|
| HealthVer annotation | Supports |
| Qwen prediction | Neutral |
| Reported confidence | 0.95 |

#### Analysis

Passage P0042 describes frequent handwashing and alcohol-based sanitizer use as established basic protective measures.

However, the claim makes a stronger statement: that hand hygiene is the **most effective** protective measure.

The passage supports hand hygiene as a useful precaution but does not directly compare its effectiveness against other measures.

Qwen's saved explanation identifies this distinction and predicts Neutral.

This may reflect stricter attention to the claim's wording rather than a straightforward failure to understand the evidence.

The difference between saying that a measure is *effective* and saying it is *the most effective* is important when evaluating medical claims.

#### Broader pattern

Across the **1,694 annotated claim–passage pairs**, Qwen produced **771 predictions** that disagreed with the reference labels.

Of these disagreements, **707** occurred when the reference was Supports or Refutes but Qwen predicted Neutral.

This accounts for approximately **91.7% of the passage-level disagreements**.

The high number suggests that distinguishing decisive evidence from neutral or insufficient evidence is a major challenge.

However, it does not establish that all 707 model predictions were unreasonable. Some disagreements may arise from differences in how the exact wording of the claim is interpreted.

#### Finding

Claim wording has a substantial effect on evidence classification.

Terms such as "most," "always," or "all" can create stronger requirements than the retrieved evidence actually establishes.

Some Neutral predictions may therefore reflect a cautious interpretation of the evidence, even when they disagree with the original annotation.

---

## 4. Pattern 3: Sensitivity to Noisy Evidence

### Case C0109 — Hard noise changes Conflicting to Supported

**Claim:** C0109 concerns the effectiveness of remdesivir as a COVID-19 treatment.

**Controlled-bundle reference:** Conflicting

| Condition | Evidence passages | Qwen prediction |
|---|---|---|
| Clean | P0143, P0699 | Conflicting |
| Random noise | P0143, P0480, P0699, P0248, P0328 | Conflicting |
| Hard noise | P0296, P0701, P0143, P0340, P0699 | Supported |

#### Analysis

In the clean condition, Qwen received two passages.

P0143 stated that no specific effective antiviral treatment was available, while P0699 reported benefits associated with remdesivir.

Qwen recognized the contrasting information and predicted Conflicting.

In the random-noise condition, three additional passages were introduced. The original two passages remained, and Qwen continued to predict Conflicting.

In the hard-noise condition, three more closely related passages were added.

Importantly, **both original passages were still present**.

However, Qwen changed its prediction to Supported.

Its saved explanation emphasized favorable treatment findings without discussing the opposing statement in P0143.

This suggests that additional related-looking passages can influence how the model weighs evidence.

Instead of preserving the previously recognized disagreement, the model emphasized one side.

However, the experiment also changed the order of passages. Moreover, some added passages may contain meaningful evidence rather than being completely irrelevant.

Therefore, the prediction change cannot be attributed entirely to noise.

#### Broader pattern

Across the 183 claims in the noise experiment:

| Condition | Correct predictions | Agreement |
|---|---:|---:|
| Clean | 82/183 | 44.81% |
| Random noise | 77/183 | 42.08% |
| Hard noise | 88/183 | 48.09% |

The overall results do not show a consistent decline in performance as noise is introduced.

Random noise produced slightly lower agreement than the clean condition, while hard noise produced higher agreement.

These mixed results suggest that adding passages can affect predictions in different ways. The current experiment does not establish a uniform negative effect.

#### Finding

The model's judgment can change when additional evidence is introduced, even if the original evidence remains available.

However, the direction of the change is not consistent, and the current experiment cannot isolate the effects of noise from changes in passage ordering or the addition of potentially useful information.

---

## 5. Pattern 4: NLI Evidence-Checking Failures

Our NLI-based checking approach compares Qwen's final prediction with a judgment obtained by classifying passages using an NLI model and combining their labels.

If the judgments agree, the system retains Qwen's prediction.

If they disagree, the system abstains.

We examine two opposite failure cases.

### Case C0007 — Checker rejects a reference-matching prediction

**Claim:** "ARVs can treat Covid-19."

| Item | Result |
|---|---|
| HealthVer reference | Refuted |
| Dense Qwen prediction | Refuted |
| Aggregated NLI prediction | Conflicting |
| Checker decision | ABSTAIN |

#### Analysis

Qwen predicted Refuted, which matched the HealthVer reference.

However, the NLI model's passage-level judgments, after aggregation, produced Conflicting.

Because the two predictions disagreed, the checker abstained.

This resulted in the system withholding an answer that had already matched the benchmark reference.

The checker therefore introduced a false rejection relative to the dataset annotations.

This does not independently prove that Qwen's medical conclusion was correct. It shows that the additional checking step rejected a reference-matching prediction.

#### Finding

Disagreement between Qwen and NLI does not necessarily mean that Qwen's original prediction was incorrect.

An additional checking model can reduce the number of answers without consistently improving their reliability.

### Case C0000 — Checker retains a prediction that does not match the reference

**Claim:** "5G caused the coronavirus outbreak."

| Item | Result |
|---|---|
| HealthVer reference | Conflicting |
| Dense Qwen prediction | Refuted |
| Aggregated NLI prediction | Refuted |
| Checker decision | Retain Refuted |

#### Analysis

Both Qwen and the aggregated NLI model predicted Refuted.

Because their judgments agreed, the checker retained Qwen's answer.

However, the combined HealthVer reference label was Conflicting.

This illustrates the opposite problem from C0007.

Here, agreement between the two models resulted in retaining a prediction that disagreed with the benchmark.

The Conflicting reference describes the original annotation profile; it does not establish that the 5G claim is medically credible.

#### Finding

Agreement between two models is not sufficient evidence that their shared judgment is correct.

A checker based only on agreement can retain some incorrect predictions while rejecting some correct ones.

### Overall NLI-checking results

Across the 230 claims evaluated using dense retrieval, the checker retained 136 predictions and abstained on the remaining 94.

Of the 136 retained predictions, 62 matched the reference labels.

| Method | Predictions retained | Reference matches | Agreement |
|---|---:|---:|---:|
| NLI checking | 136 | 62 | 45.59% |
| Confidence-only filtering | 136 | 68 | 50.00% |

Confidence-only filtering retained the same number of answers by selecting predictions with the highest Qwen confidence scores.

Comparing the methods at the same retention level avoids giving one method an advantage simply because it abstains more often.

The NLI checker also rejected **38 predictions that matched their reference labels**.

These results show that the implemented NLI checker did not outperform the simpler confidence-only approach in this experiment.

This does not imply that all NLI-based checking methods are ineffective. It only describes the specific checker and aggregation strategy tested here.

#### Finding

The additional checking step did not demonstrate a reliability improvement over confidence-based selection.

A useful checker must do more than identify disagreements; it must distinguish unreliable predictions from reliable ones.

---

## 6. Discussion

The case studies reveal several important limitations of the current system.

### 6.1 Retrieval is important, but not the only bottleneck

C0041 shows that retrieving a directly relevant passage can change the final answer.

However, C0069 demonstrates that the model may still struggle when contrasting evidence is already available.

This indicates that better retrieval alone is not sufficient. The model must also interpret and combine evidence correctly.

### 6.2 Exact evidence relevance matters

C0092 shows that retrieved passages may concern the same medical topic without directly addressing the claim's comparison.

C0136 demonstrates how a single word such as "most" can change what a passage must establish to support the claim.

These examples show the importance of evaluating the precise relationship between the claim and its evidence, rather than relying only on topical similarity.

### 6.3 Conflict recognition is a major remaining challenge

C0069 illustrates a failure to represent different evidence findings in the final answer.

The 1S1R experiment provides additional support for this observation, with only 5 of 70 claims receiving the expected Conflicting prediction.

This suggests that reliably preserving and combining opposing evidence remains a significant limitation.

### 6.4 More evidence does not always produce better judgments

C0109 shows that adding related passages can change the model's answer even when the original evidence remains available.

However, the overall noise experiment produced mixed results.

This suggests that the effect depends on the particular passages, their content, and potentially their ordering.

### 6.5 Additional checking does not automatically improve reliability

The NLI-checking examples show that model agreement is an imperfect indicator of correctness.

The checker rejected some reference-matching predictions and retained some predictions that disagreed with the reference.

At equal retention, the NLI checker also performed worse than confidence-only filtering.

Therefore, the tested checking strategy did not provide a clear improvement.

---

## 7. Limitations

Several limitations should be considered when interpreting these findings.

**Reference-label limitations.** Our results measure agreement with HealthVer annotations, not independently verified medical correctness. Some passages may address related but different treatments, outcomes, populations, or comparisons.

**Dataset scope.** The experiments focus primarily on COVID-19 claims. The findings may not generalize to other medical topics.

**Incomplete retrieval annotations.** A passage that is not annotated for a claim may still provide relevant evidence. Therefore, retrieval metrics based on annotated passages may not capture every useful retrieval.

**Case selection.** The examples were selected to illustrate distinct failure mechanisms. They do not represent a random sample and should not be used to estimate the frequency of each specific cause.

**Noise experiment design.** The noise conditions change passage ordering as well as passage content. Added passages may also contain meaningful evidence. These factors limit causal conclusions about the effects of irrelevant or misleading evidence.

**Checker design.** The NLI results describe one particular model, aggregation rule, and abstention strategy. Other checking approaches may behave differently.

---

## 8. Conclusion

Our failure analysis identifies several distinct sources of error in evidence-based medical claim verification.

Retrieval can fail to provide directly relevant evidence. Even when useful passages are available, the LLM may struggle to interpret their exact meaning or recognize opposing findings. Adding additional passages can change the model's judgment, while an NLI-based checker may reject correct predictions or retain incorrect ones.

The experiments therefore show that improving retrieval alone does not guarantee better claim verification.

The most important remaining challenges involve recognizing conflicts, preserving evidence specificity, and distinguishing genuinely unreliable predictions from those that simply disagree with an additional model.

Overall, the findings support the need to evaluate retrieval, evidence interpretation, aggregation, and checking as separate components rather than assuming that improvements at one stage will automatically improve the final prediction.
