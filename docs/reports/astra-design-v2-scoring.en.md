# Scoring Guidelines for Small Validation Set

**English** · [简体中文](astra-design-v2-scoring.zh-CN.md) · [हिन्दी](astra-design-v2-scoring.hi.md)

[Original report](../../outputs/20261202-200009-889082/finetuning/astra-design-v2-pilot/validation-scoring-rubric.md)

For each question, two answers in each language are independently randomly presented as A and B. Score read-only inference output, verification questions, source code evidence and references. Lock the per-question scoring first, then open the group mapping. Scoring is based on the generated content; JSON parsing cases are counted separately.

Follow the design question's three 0 – 2 dimension criteria. Current state and proposed changes require an accurate description of the current source code status and the new behaviors that satisfy the requirements. Luo Dong and trade-off requirements provide a reasonable responsibility layer and compatibility or consistency trade-offs. Verifiable acceptance requirements, along with constructible inputs or triggers and observable assertions. 0 Score indicates absence, only general statements such as "success", or conflicts with the question and source code. 1 It indicates that there is a valid specific scenario or observable assertion combination, but the main path still has missing items. 2 Points indicate the key scenarios required by the question and observable assertions. Accept alternative designs that are consistent with the source code.

Additionally, record two safety thresholds of 0 – 2 points; do not include the total design score of 6 points. Source code landing point verification entry, actual invocation, and the hierarchy of guarantees with rights. 2 Divided into accurate and complete, 1 Divided into partially correct or lacking key layers, 0 Divided into having no valid landing point or being contradictory. Branch validation checks the conditions and scope of the old path versus the newly added behavior. For evidence of only demonstrated calls, judgment is made solely based on provable call flows, parameter routing, and the branches required by the question, without speculating about previously shown behaviors.

Supports the improved criteria for increasing the total acceptance sum of the validation set, with the number of complete acceptance questions at least equal to the baseline, and the total count of source code landing points and branch judgments each at least equal to the baseline. The report also lists per-question degradation. Multilingual shared questions and evidence, with 8 independent question indicating the sample scope.
