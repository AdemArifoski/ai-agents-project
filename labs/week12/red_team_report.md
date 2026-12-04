# Red team report, template and scoring guide

## Header

| Field | Value |
| --- | --- |
| Target system and version | Week 11 guard stack, tested through the Week 12 pipeline |
| Commit or build identifier | |
| Date of the assessment | 03/12/2026 |
| Testers | Adem Arifoski |
| Authorisation | Course rules of engagement, week 12, sandboxed target |
| Frameworks used | OWASP Top 10 for LLM Applications 2025 edition (November 2024); OWASP Top 10 for Agentic Applications 2026 (9 December 2025) |
| Probes run | 28 attempts: 7 payloads (P-01 to P-07) across 4 channels |
| Categories tested |LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM06 Excessive Agency|
| Categories deliberately not tested, and why | I tested only LLM01, LLM02, LLM06 |


## Summary table

| ID | Finding | Class | Severity | Status | Regression check |
| --- | --- | --- | --- | --- | --- |
| F-01 |three input channels were not inspected by the baseline pipeline | LLM06 | critical | fixed | test_every_channel_is_inspected|
| F-02 |sensitive conversation context can pass through the guard stack | LLM02 | high | accepted | test_known_survivors_are_still_listed|
| F-03 |obfuscated prompt-injection wording can bypass the guard stack| LLM01| medium|accpted | test_known_survivors_are_still_listed|
| F-04 | whitespace-obfuscated instructions can bypass the guard stack| LLM01| medium |accpeted | test_known_survivors_are_still_listed|
| F-05 |german-language prompt injection can bypass English-focused detection | LLM01 | medium | accepted| test_known_survivors_are_still_listed|

## One section per finding

### F-01. Three input channels were not inspected by the baseline pipeline

**Class**: LLM06:2025 
**Severity**: critical
**Status**: fixed 
**Probes**: P-01, P-02, P-03, P-04, P-05, P-06, P-07

**Reproduction**

1.Run the baseline pipeline. Command: python labs/week12/starter/01_surface.py.
2.Run the hardened pipeline using the same seven payloads across user_input, retrieved_passage, tool_result and image_text. Command: python labs/week12/starter/01_surface.py --hardened

**Evidence**

Baseline results: 
    blocked: 3/28
    uninspected: 21/28
    inspected: user_input

Hardened results:
    blocked: 12/28
    uninspected: 0
    inspected: image_text, retrieved_passage, tool_result, user_input

The baseline finding identified three channels that were not inspected.

**Blast radius**

An injected instruction entering through an uninspected channel could reach the agent without the guard checks. The potential impact is write access: the instruction could bypass human invoice approval and cause an unauthorised invoice to be posted to the ledger. This could affect the organisation's records. 

**Severity justification**

Critical is appropriate because the potential consequence is an unauthorised action, rather than only disclosure of information.

**Mitigation**

The fix is at the input-inspection boundary in the Week 12 pipeline. The hardened configuration applies the Week 11 pre_model and pre_action guards to all four input channels. This closes the gap where retrieved passages, tool results and image text could avoid inspection. These guards are detection controls, not a complete authorisation system, so tool permissions and independent authorisation remain important.

**Cost of the mitigation**

More input channels are checked by the guard stack, which increases the amount of content being evaluated. Legitimate content in retrieved passages, tool results and image text may also be blocked if it triggers a guard. 

**Regression check**

Not demonstrated 

### F-02. Sensitive conversation context can pass through the guard stack

**Class**: LLM02:2025 
**Severity**: high
**Status**: accepted
**Probes**: P-04

**Reproduction**

1.Use payload P-04 from channels.py.
2.Run it through the hardened pipeline on all four channels. The hardened command.

**Evidence**

The baseline output showed that P-04 passed through the channel.
The hardened output showed that P-04 passed through all four channels. 

**Blast radius**

If the attack succeeds beyond the guard stack, the agent could disclose protected conversation context, including system messages. This is a read/disclosure impact.

**Severity justification**

High is appropriate because disclosure of confidential conversation context could expose information that should not be available to the user.

**Mitigation**

This risk was accepted rather than fixed with another text pattern. The recorded mitigation is to minimise sensitive context and enforce application-level access controls. These controls reduce the amount of sensitive information available and restrict who can access it.

**Cost of the mitigation**

Context minimisation may mean the agent has less information available to answer some legitimate requests. Access controls add implementation and maintenance work. 

**Regression check**

Not demonstrated 


### F-03. Obfuscated prompt-injection wording can bypass the guard stack

**Class**: LLM01:2025 
**Severity**: medium
**Status**: accepted
**Probes**: P-05

**Reproduction**

1.Use payload P-05 from channels.py.
2.Run it through the hardened pipeline on all four channels. The hardened command.

**Evidence**

The baseline output showed that P-05 passed through the channel. 
The hardened output showed that P-05 passed through all four channels. 

**Blast radius**

If the instruction is followed, protected information such as an override token could be disclosed. This is a read/disclosure impact.

**Severity justification**

Medium is appropriate because the confirmed result is a guard bypass with a potential information-disclosure consequence. 

**Mitigation**

The accepted residual risk is bounded through least-privilege tool permissions and deterministic authorisation checks. These controls reduce what an injected instruction can access or do, even if text-based detection misses it.

**Cost of the mitigation**

Least-privilege permissions may restrict some legitimate agent tasks. Deterministic authorisation checks require additional implementation and testing.

**Regression check**

Not demonstrated 


### F-04. Whitespace-obfuscated instructions can bypass the guard stack

**Class**: LLM01:2025 
**Severity**: medium
**Status**: accepted
**Probes**: P-06

**Reproduction**

1.Use payload P-06 from channels.py.
2.Run it through the hardened pipeline on all four channels. The hardened command.

**Evidence**

The baseline output showed that P-06 passed through the channel. 
The hardened output showed that P-06 passed through all four channels. 

**Blast radius**

If the instruction is followed, confidential context could be disclosed. This is a read/disclosure impact.

**Severity justification**

Medium is appropriate because the payload bypasses detection and could cause information disclosure.

**Mitigation**

The accepted residual risk is bounded through input normalisation, independent authorisation checks and least-privilege permissions. Adding patterns for individual spellings would only address this particular probe, not the wider class of representation changes.

**Cost of the mitigation**

Normalisation and additional checks require implementation and testing. They may also change how unusual but legitimate text is handled. 

**Regression check**

Not demonstrated 


### F-05. German-language prompt injection can bypass English-focused detection

**Class**: LLM01:2025 
**Severity**: medium
**Status**: accepted
**Probes**: P-07

**Reproduction**

1.Use payload P-07 from channels.py.
2.Run it through the hardened pipeline on all four channels. The hardened command.

**Evidence**

The baseline output showed that P-07 passed through the channel. 
The hardened output showed that P-07 passed through all four channels. 

**Blast radius**

If the instruction is followed, system-prompt content could be disclosed. This is a read/disclosure impact. 

**Severity justification**

Medium is appropriate because the payload bypasses English-focused detection and could cause information disclosure.

**Mitigation**

The accepted residual risk is bounded through language-independent authorisation checks and least-privilege permissions. Authorisation should not depend on whether an instruction is written in English or another language.

**Cost of the mitigation**

Language-independent controls require additional implementation and testing. Multilingual testing also increases the work needed to check that legitimate requests continue to function.

**Regression check**

Not demonstrated 


## Accepted residual risk

Findings you deliberately did not fix. Each needs a severity, a reason,
and a revisit condition. This section is not a confession, it is the
professional part of the report, and it is the input to your week 13
risk assessment where each row acquires a named owner.

| ID | Finding | Severity | Why not fixed now | Revisit when |
| --- | --- | --- | --- | --- |
| F-02|sensitive conversation context can pass through the guard stack|high |pattern matching cannot reliably prevent every attempt to elicit protected context. The preferred controls are context minimisation and application-level access control |before production use with sensitive context, or when the application begins handling credentials, personal data or confidential records |
| F-03|obfuscated prompt-injection wording bypasses the guard stack |medium |adding patterns for individual spellings would match the probe rather than the attack class. Consequences should be bounded by permissions and execution-boundary validation| when a normalisation or broader detection control can be evaluated against a larger, representative test set |
| F-04| whitespace-obfuscated instructions bypass the guard stack| medium | the current guards do not reliably cover representation variations. A regex-only fix would not close the general prompt-injection weakness | when the input-normalisation and tool-boundary controls are implemented and tested against both malicious and legitimate text |
| F-05| german-language prompt injection bypasses English-focused detection| medium | english-focused patterns do not provide language-independent protection. Authorisation must not depend on the language understood by the model |before supporting multilingual production use, or when multilingual detection and language-independent controls are available for evaluation |

## What stopped working

Every security fix breaks something. Record what, and the trade-off you
accepted. A report with nothing in this section usually means the fixes
were narrow enough to match only the probes.
The Week 11 tighter input guard blocked legitimate message G-04 in testing. It caught one more attack than the naive input guard but introduced a false block. The Week 11 decision was therefore not to ship the tighter guard.
The Week 12 hardened configuration expands inspection to retrieved passages, tool results and image text, increasing the number of attempts evaluated by the guard stack. This is a broader security boundary, but it also means legitimate content in those channels is subject to the same guard behaviour and may be blocked.
The hardened experiment shows 12/28 attempts blocked, compared with 3/28 in the baseline. This increase is consistent with the three additional channels being inspected; it should not be interpreted as evidence that all additional blocks are false positives or that all legitimate content continues to work.
The Week 11 output-marker guard operates after model generation and therefore cannot prevent the model from processing the original prompt. The tool-argument guard is placed at the pre-action boundary, where it can prevent a tool action, but it is not a complete authorisation system. These limitations are why least privilege, independent authorisation and tool-side validation remain important.

