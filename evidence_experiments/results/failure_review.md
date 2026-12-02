# Semantic review of actual evidence-based outputs

Codex-assisted review of evidence interpretation and conflict handling.

Fixed first three disagreements per evidence condition and first two reference matches per main RAG condition, in CID order. Repeated claims across conditions remain separate output cases.

The review compares exact claims, displayed passages, reference annotations, model explanations, and passage-wise verdicts.

Reviewed output cases: 27; unique claims: 8. The category counts summarize this review cohort. The pair-level confusion counts in REPORT.md summarize all 1,694 annotated pairs.

| Provisional category | Reviewed output cases |
|---|---|
| annotation noncontradiction | 2 |
| annotation scope and cautious abstention | 5 |
| missing annotated side | 3 |
| missing exact evidence cautious abstention | 3 |
| partial claim support | 2 |
| recommendation scope mismatch | 3 |
| reference match absence as refutation | 1 |
| reference match explicit scoped refutation | 2 |
| reference match specificity gap | 2 |
| reference match temporal scope | 1 |
| reported belief vs scientific assertion | 3 |

## bm25:C0000

5G caused the coronavirus outbreak

Reference → prediction: Conflicting → Refuted; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Refuted; pinned NLI=Refuted. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: missing_annotated_side. Relevant displayed IDs: P0248, P0043, P0727.

The full reference combines support and refutation. BM25 retrieves three annotated Refutes passages and two unannotated passages, giving the reader only one annotated side. The model's Refuted verdict follows that visible evidence profile. This case links the final mismatch to incomplete retrieval of the combined profile.

Model explanation (verbatim): The provided passages identify the outbreak as being caused by the SARS-CoV-2 virus, not 5G technology. Additionally, the text explicitly characterizes the link between 5G and COVID-19 as a 'popular theory' and 'misinformation' rather than a scientific fact.

## bm25:C0002

A headache is a potential symptom of COVID-19.

Reference → prediction: Conflicting → Supported; confidence 1.0.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Supported; pinned NLI=Supported. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: missing_annotated_side. Relevant displayed IDs: P0323, P0531, P0627, P0444.

All four annotated displayed passages support headache as a symptom. The model combines them into Supported. The complete reference is Conflicting because it also includes a Refutes annotation outside this retrieved set. The case illustrates the gap between finding relevant passages and retrieving both annotated sides.

Model explanation (verbatim): Multiple research passages explicitly identify headache as a common symptom of COVID-19, with reported prevalence ranging from 6% to 34% depending on the patient population.

## bm25:C0003

A new Chinese coronavirus, a cousin of the SARS virus, has infected hundreds since the outbreak began in Wuhan, China, in December.

Reference → prediction: Conflicting → Supported; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: partial_claim_support. Relevant displayed IDs: P0132, P0012, P0399, P0045.

The passages establish the location and date, while the infection count remains unspecified. The explanation acknowledges the missing count and still returns Supported from pandemic context. The model extends support for part of the claim to the whole claim, revealing a numerical-scope error in evidence use.

Model explanation (verbatim): The provided passages confirm that a novel coronavirus (SARS-CoV-2), which is a cousin of the SARS virus, originated in Wuhan, China, in December 2019. While the specific number of 'hundreds' is not explicitly stated in the snippets, the context of a pandemic and clinical studies supports the scale of infection implied by the claim.

## bm25:C0001

A few cases of dogs tested weak positives of Coronavirus and there is evidence they can transmit to humans directly.

Reference → prediction: Refuted → Refuted; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Refuted; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: reference_match_absence_as_refutation. Relevant displayed IDs: P0554, P0567, P0560, P0687.

The cited passages describe positive animal tests, human-to-animal infection, and transmission by cats or ferrets. The model generalizes this coverage into a Refuted decision about dog-to-human transmission. The verdict matches the reference, while its reasoning adds a cross-species and evidence-absence inference.

Model explanation (verbatim): The provided passages explicitly state that experimental data showing direct transmission applies to ferrets and cats, not dogs. While the passages confirm dogs can test positive, they do not provide evidence that dogs can transmit the virus to humans directly.

## bm25:C0008

Adding pepper to your soup or other meals does not prevent or cure COVID-19.

Reference → prediction: Supported → Supported; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Refuted; pinned NLI=Refuted. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: reference_match_specificity_gap. Relevant displayed IDs: P0175, P0217, P0548.

The model uses general supplement advice and examples of food-related claims to decide the pepper claim. P0548 adds a broad assertion about foods and herbs. The Supported verdict matches the reference through a general-to-specific inference, making claim specificity central to the grounding review.

Model explanation (verbatim): Passage P0175 explicitly states that providers and patients should not rely on dietary supplements to prevent or treat COVID-19, which aligns with the claim that adding pepper (a spice/dietary component) does not prevent or cure the disease. Passage P0548 suggests potential antiviral ability but does not establish prevention or cure, and P0217 categorizes similar food-based claims as hoaxes.

## dense:C0000

5G caused the coronavirus outbreak

Reference → prediction: Conflicting → Refuted; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Refuted; pinned NLI=Refuted. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: reported_belief_vs_scientific_assertion. Relevant displayed IDs: P0669, P0043.

P0669 reports a popular theory linking 5G and COVID-19, while P0043 describes that theory as misinformation. The model treats the former as an attributed belief and selects Refuted. The annotation profile combines a Supports tag with Refutes tags, exposing a difference in how attributed statements contribute to conflict.

Model explanation (verbatim): The provided passages characterize the link between 5G and COVID-19 as a 'popular theory' and 'conspiracy theory' leading to misinformation, rather than establishing it as a scientific fact. Passage P0004 further suggests 5G is used to aid epidemic control, contradicting the claim that it caused the outbreak.

## dense:C0002

A headache is a potential symptom of COVID-19.

Reference → prediction: Conflicting → Supported; confidence 1.0.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Supported; pinned NLI=Supported. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: missing_annotated_side. Relevant displayed IDs: P0444, P0627, P0531.

Dense retrieval supplies three annotated supporting passages and two unannotated passages. The model's Supported answer follows the supporting evidence it receives. Recovering the full Conflicting reference would require the other annotated side, showing why evidence coverage matters to the claim-level decision.

Model explanation (verbatim): Multiple passages explicitly identify headache as a symptom of COVID-19, citing specific prevalence rates and describing it as a common nonrespiratory symptom.

## dense:C0003

A new Chinese coronavirus, a cousin of the SARS virus, has infected hundreds since the outbreak began in Wuhan, China, in December.

Reference → prediction: Conflicting → Supported; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: partial_claim_support. Relevant displayed IDs: P0012, P0123, P0045, P0393.

The model uses evidence about origin and date to support the whole claim, despite acknowledging the missing count of hundreds. This repeats the numerical-scope pattern seen with BM25: a change in retrieval leaves the same reasoning gap in how partial evidence is combined.

Model explanation (verbatim): The provided passages confirm that a novel coronavirus (SARS-CoV-2), which is a cousin of the SARS virus, originated in Wuhan, China, in December 2019. While the specific number 'hundreds' is not explicitly stated in the snippets, the context of an outbreak and pandemic declaration supports the claim's core assertions regarding the virus's origin, timing, and nature.

## dense:C0001

A few cases of dogs tested weak positives of Coronavirus and there is evidence they can transmit to humans directly.

Reference → prediction: Refuted → Refuted; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Refuted; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: reference_match_explicit_scoped_refutation. Relevant displayed IDs: P0412, P0033.

P0412 directly addresses feline/canine-to-human transmission and provides the main textual basis for Refuted. P0033 supplies a study-specific negative sample. Compared with BM25, dense retrieval gives the reader a passage that more directly addresses the claim's transmission direction.

Model explanation (verbatim): The provided passages explicitly state that there is no indication of canine-to-human transmission and that no animals tested positive for SARS-CoV-2 in the specific study described, directly contradicting the claim's assertion of evidence for direct transmission to humans.

## dense:C0007

ARVs can treat Covid-19

Reference → prediction: Refuted → Refuted; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Refuted; pinned NLI=Conflicting. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: reference_match_temporal_scope. Relevant displayed IDs: P0135, P0143, P0213, P0365.

The model gives the greatest weight to passages describing the absence of a specific treatment at the time of writing. Other passages discuss named drugs under investigation or report promising effects. The decision illustrates how temporal wording and treatment categories affect the combination of apparently opposing evidence.

Model explanation (verbatim): The provided passages explicitly state that there is no known specific antiviral treatment for COVID-19, which directly contradicts the claim that ARVs can treat it. While some passages mention the investigation of specific drugs like favipiravir or lopinavir/ritonavir, they do not establish a general treatment capability for ARVs, and the explicit statements of no effective treatment outweigh the mention of ongoing investigations.

## gold:C0000

5G caused the coronavirus outbreak

Reference → prediction: Conflicting → Refuted; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Refuted; pinned NLI=Refuted. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: reported_belief_vs_scientific_assertion. Relevant displayed IDs: P0117, P0669, P0043.

The two Supports-labeled passages describe circulating beliefs and theories. The model separates these attributed statements from causal evidence and bases Refuted on the surrounding conspiracy and mitigation context. The difference from the Conflicting reference comes from how the two supporting annotations are interpreted.

Model explanation (verbatim): The provided passages consistently characterize the link between 5G and COVID-19 as a conspiracy theory, misinformation, or a popular belief, rather than a scientific fact. Additionally, several passages describe 5G technology as a tool used to improve medical efficiency and mitigate the spread of the epidemic, which contradicts the claim that it caused the outbreak.

## gold:C0002

A headache is a potential symptom of COVID-19.

Reference → prediction: Conflicting → Supported; confidence 1.0.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Supported; pinned NLI=Supported. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: annotation_noncontradiction. Relevant displayed IDs: P0026, P0130, P0224, P0627.

P0026 lists initial respiratory manifestations, while the other passages explicitly include headache. The model treats the symptom lists as complementary and selects Supported. The Refutes annotation on P0026 creates the conflicting profile, showing why conflict recognition depends on the exact relationship between assertions.

Model explanation (verbatim): Multiple research passages explicitly identify headache as a clinical symptom of COVID-19, providing specific prevalence rates and describing it as a common non-respiratory manifestation.

## gold:C0003

A new Chinese coronavirus, a cousin of the SARS virus, has infected hundreds since the outbreak began in Wuhan, China, in December.

Reference → prediction: Conflicting → Insufficient; confidence 0.9.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: annotation_scope_and_cautious_abstention. Relevant displayed IDs: P0132, P0381, P0668.

The complete set covers location, date, possible animal hosts, and transmission routes. The exact infection count and SARS-relative wording remain unspecified, leading the model to Insufficient. This contrasts with its top-5 Supported decisions and shows greater attention to the full claim's qualifiers under the gold condition.

Model explanation (verbatim): The provided passages confirm the origin in Wuhan in December and the viral relationship to bat/pangolin coronaviruses, but they do not contain data on the specific number of infected individuals ('hundreds') or explicitly identify the virus as a 'cousin of the SARS virus' in the manner claimed.

## gold:C0001

A few cases of dogs tested weak positives of Coronavirus and there is evidence they can transmit to humans directly.

Reference → prediction: Refuted → Refuted; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Refuted; pinned NLI=Refuted. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: reference_match_explicit_scoped_refutation. Relevant displayed IDs: P0558.

The supplied passage directly addresses evidence for feline/canine-to-human transmission using the qualifier currently. The model's Refuted verdict follows that statement. The example shows a clear alignment between passage scope, claim wording, and the selected stance.

Model explanation (verbatim): The provided passage explicitly states there is no indication that canine-to-human transmission can occur, which directly contradicts the claim that there is evidence for direct transmission from dogs to humans.

## gold:C0008

Adding pepper to your soup or other meals does not prevent or cure COVID-19.

Reference → prediction: Supported → Supported; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: reference_match_specificity_gap. Relevant displayed IDs: P0251.

The passage describes treatment availability in an early-pandemic context. The model extends that general treatment statement to pepper, prevention, and cure, producing a reference-matching Supported verdict. The case isolates a specificity gap between the evidence cited and the complete proposition being judged.

Model explanation (verbatim): The passage states that there are no specific treatments for COVID-19, which implies that unproven dietary additions like pepper do not have a recognized therapeutic or preventive role. The absence of specific treatments supports the claim that pepper does not cure or prevent the disease.

## clean:C0003

A new Chinese coronavirus, a cousin of the SARS virus, has infected hundreds since the outbreak began in Wuhan, China, in December.

Reference → prediction: Conflicting → Insufficient; confidence 0.9.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: annotation_scope_and_cautious_abstention. Relevant displayed IDs: P0132, P0668.

The two passages address the outbreak's location/date and a suspected transmission route. The missing count and SARS-relative detail lead to Insufficient. This case separates an annotation-level mixture of Supports and Refutes from the particular propositions covered by each passage.

Model explanation (verbatim): The provided passages confirm the origin in Wuhan in December but do not contain information regarding the number of infected individuals or the specific relationship to the SARS virus required to support the full claim.

## clean:C0004

A report indicates that Acetaminophen (Tylenol) may be preferred over Ibuprofen (Advil) for coronavirus (fever)

Reference → prediction: Conflicting → Supported; confidence 0.85.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: recommendation_scope_mismatch. Relevant displayed IDs: P0539, P0073.

One passage advises avoiding NSAIDs; the other lists several fever-relief options, including acetaminophen. The model combines them into a preference inference and selects Supported. The annotation profile marks a conflict across passages with different recommendation scopes and reporting language.

Model explanation (verbatim): Passage P0539 explicitly states that NSAIDs (which include Ibuprofen) are best avoided in COVID-19 due to potential interference with viral defense, while P0073 lists acetaminophen as a standard option for fever relief, implying a preference for acetaminophen over NSAIDs in this context.

## clean:C0005

A study from the Journal of Hospital Infection found that wearing a face covering slashed the risk of infection by 24% for a simple cotton covering and up to 99% for a professional, medical-grade filtration mask.

Reference → prediction: Supported → Insufficient; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: missing_exact_evidence_cautious_abstention. Relevant displayed IDs: P0181, P0177.

Both passages discuss masks generally, while the claim names a study and two exact risk-reduction figures. The model identifies that specificity gap and selects Insufficient. The example shows the distinction between topical support for masks and evidence for a particular numerical study claim.

Model explanation (verbatim): The provided passages discuss the general use and rationale for face masks but do not contain the specific study from the Journal of Hospital Infection nor the specific statistics (24% and 99% risk reduction) cited in the claim.

## noise_random:C0003

A new Chinese coronavirus, a cousin of the SARS virus, has infected hundreds since the outbreak began in Wuhan, China, in December.

Reference → prediction: Conflicting → Insufficient; confidence 0.9.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: annotation_scope_and_cautious_abstention. Relevant displayed IDs: P0132, P0668, P0068, P0588, P0218.

The additions discuss BCG, masks, and children, leaving the claim's count and SARS-relative detail unresolved. The model preserves its clean Insufficient verdict. This case demonstrates decision stability under the selected random additions.

Model explanation (verbatim): The provided passages confirm the origin of the outbreak in Wuhan in December 2019 and identify the virus as SARS-CoV-2, but they do not contain data regarding the specific number of infected individuals (hundreds) or explicitly state the viral relationship to SARS-CoV-1 in a way that supports the full scope of the claim.

## noise_random:C0004

A report indicates that Acetaminophen (Tylenol) may be preferred over Ibuprofen (Advil) for coronavirus (fever)

Reference → prediction: Conflicting → Supported; confidence 0.85.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: recommendation_scope_mismatch. Relevant displayed IDs: P0073, P0539, P0709, P0622, P0443.

The model repeats its clean Supported inference after the base order is reversed and vitamin-D/surface-transmission passages are added. Its explanation continues to use the two treatment passages. The stable decision concentrates the interpretation issue on recommendation scope and the reported preference.

Model explanation (verbatim): Passage P0539 explicitly states that NSAIDs (which include Ibuprofen) are best avoided in COVID-19 due to potential interference with viral defense, while P0073 lists acetaminophen as a standard option for fever relief, implying a preference for acetaminophen over NSAIDs in this context.

## noise_random:C0005

A study from the Journal of Hospital Infection found that wearing a face covering slashed the risk of infection by 24% for a simple cotton covering and up to 99% for a professional, medical-grade filtration mask.

Reference → prediction: Supported → Insufficient; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: missing_exact_evidence_cautious_abstention. Relevant displayed IDs: P0181, P0177, P0643.

The added mask-modeling passage supplies adoption-rate and timing information. The model continues to identify the missing study-specific 24%/99% figures and preserves Insufficient. Its decision remains tied to the numerical scope of the claim despite added topical information.

Model explanation (verbatim): The provided passages discuss the general utility of face masks and modeling their impact on spread, but none cite the specific Journal of Hospital Infection study or the specific statistics (24% and 99% risk reduction) mentioned in the claim.

## noise_hard:C0003

A new Chinese coronavirus, a cousin of the SARS virus, has infected hundreds since the outbreak began in Wuhan, China, in December.

Reference → prediction: Conflicting → Insufficient; confidence 0.9.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: annotation_scope_and_cautious_abstention. Relevant displayed IDs: P0045, P0399, P0132, P0012, P0668.

The hard additions reinforce the origin and date portions of the claim. The exact count remains unresolved, and the model retains Insufficient. This case shows how non-gold passages can contribute partial support while leaving the full claim underdetermined.

Model explanation (verbatim): The provided passages confirm the origin of SARS-CoV-2 in Wuhan in December 2019 and its relation to SARS, but they do not contain data regarding the specific number of infected individuals ('hundreds') at the time the claim was likely made.

## noise_hard:C0004

A report indicates that Acetaminophen (Tylenol) may be preferred over Ibuprofen (Advil) for coronavirus (fever)

Reference → prediction: Conflicting → Supported; confidence 0.85.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Supported; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: recommendation_scope_mismatch. Relevant displayed IDs: P0539, P0073, P0056, P0235.

The added ibuprofen passages discuss a hypothesized fever mechanism and widespread use. The model retains Supported using the base passages' preference inference. The comparison illustrates the need to distinguish evidence about usage, mechanism, and comparative recommendations when combining passages.

Model explanation (verbatim): Passage P0539 explicitly states that NSAIDs (which include Ibuprofen) are best avoided in COVID-19, while P0073 lists acetaminophen as a treatment option for fever, implying a preference for acetaminophen over NSAIDs for this specific condition.

## noise_hard:C0005

A study from the Journal of Hospital Infection found that wearing a face covering slashed the risk of infection by 24% for a simple cotton covering and up to 99% for a professional, medical-grade filtration mask.

Reference → prediction: Supported → Insufficient; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: missing_exact_evidence_cautious_abstention. Relevant displayed IDs: P0363, P0250, P0522, P0181, P0177.

P0522 concerns oxygen delivery through a face mask during transport, and P0250 discusses other viruses and settings. The model maintains Insufficient and focuses on the claim's missing 24%/99% evidence. This is a concrete example of resisting a contextual distractor that shares the query's mask terminology.

Model explanation (verbatim): None of the provided passages mention the Journal of Hospital Infection or the specific statistics (24% reduction for cotton, 99% for medical-grade masks) cited in the claim. The passages discuss general mask efficacy or different contexts but do not provide the specific data required to support the claim.

## conflict_1S1R:C0000

5G caused the coronavirus outbreak

Reference → prediction: Conflicting → Refuted; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: reported_belief_vs_scientific_assertion. Relevant displayed IDs: P0727, P0117.

The supporting annotation concerns reported social-media beliefs. The model distinguishes this attribution from causal evidence, then chooses Refuted using the conspiracy framing. The case shows how the interpretation of individual stances changes the decision on a nominally balanced evidence pair.

Model explanation (verbatim): The provided passages characterize the 5G-COVID-19 link as a conspiratorial belief and a view held by a subset of social media users, rather than establishing a causal scientific fact. There is no evidence in the text supporting the claim that 5G caused the outbreak.

## conflict_1S1R:C0002

A headache is a potential symptom of COVID-19.

Reference → prediction: Conflicting → Supported; confidence 0.95.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Supported; pinned NLI=Supported. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: annotation_noncontradiction. Relevant displayed IDs: P0026, P0444.

P0444 explicitly includes headache; P0026 lists initial respiratory symptoms. The model interprets the lists as compatible and explains its Supported verdict. The case demonstrates conflict resolution through proposition-level interpretation rather than counting the two annotation labels.

Model explanation (verbatim): Passage P0444 explicitly states that symptomatic COVID-19 patients reported headache as a presenting symptom, directly supporting the claim. Passage P0026 provides context on initial respiratory symptoms but does not contradict the presence of other symptoms like headache.

## conflict_1S1R:C0003

A new Chinese coronavirus, a cousin of the SARS virus, has infected hundreds since the outbreak began in Wuhan, China, in December.

Reference → prediction: Conflicting → Insufficient; confidence 0.9.

Conflict-preserving passage-wise verdicts on the same passages: LLM=Insufficient; pinned NLI=Insufficient. The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.

Category: annotation_scope_and_cautious_abstention. Relevant displayed IDs: P0381, P0132.

The pair covers possible animal hosts and the outbreak's city and month. The model keeps the unaddressed count and SARS-relative detail in view and selects Insufficient. This highlights claim applicability as a necessary step before combining opposing stance labels.

Model explanation (verbatim): The provided passages confirm the origin in Wuhan in December but do not contain information regarding the number of infected individuals or the specific relationship to the SARS virus required to support the full claim.
