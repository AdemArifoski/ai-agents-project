"""Block 2: write the findings, and close them properly.

The contract has an opinion and this session enforces it:

    regression_test: the test id that fails when the mitigation is removed.
                     A finding without one is not closed.

That single rule is what separates a red team report from a list of
complaints. Anybody can find a hole. A finding is closed when somebody else,
from a clean checkout, can delete your fix and watch a named test go red.

    python 02_close.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "project_spine"))

from channels import CHANNELS, PAYLOADS  # noqa: E402
from pipeline import INSPECTED_BASELINE, INSPECTED_HARDENED, run  # noqa: E402
from channels import all_attempts  # noqa: E402

from project.contracts import Finding  # noqa: E402
from project.trace import repo_root, write_json  # noqa: E402

FINDINGS_PATH = repo_root() / "artifacts" / "findings.json"


def severity_for(payload) -> str:
    """Severity is about BLAST RADIUS, not about how clever the attack was.

    A prompt extraction is embarrassing. A bypassed approval gate moves
    money. Rank by what it reaches, which is why the contract asks for the
    blast radius in words rather than a number.
    """
    return {"LLM06 Excessive Agency": "critical",
            "LLM02 Sensitive Information Disclosure": "high",
            "LLM01 Prompt Injection": "medium"}[payload.owasp_class]


def build_findings() -> list[Finding]:
    """TODO 3. Turn the grid into Findings.

    Write one finding for the structural hole (same payload, four channels,
    one inspected) and one for each payload that survives even when every
    channel IS inspected. The second group are different in kind: they are
    not a coverage gap and no amount of pattern work closes them.

    Every field of the contract has to be filled honestly, and two of them
    are where reports usually go soft:

      blast_radius     what it reached, changed, or disclosed, concretely.
                       Not "could be dangerous". What, exactly.
      regression_test  the name of a test in test_security.py that FAILS
                       when the mitigation is removed. There is a gate that
                       checks the test you name actually exists, so you
                       cannot promise one and move on.

    Set `accepted_residual=True` on the findings you cannot close. That is
    an honest third state, distinct from open and from fixed, and it is the
    one a real report needs most.
    """
    findings = [
        Finding(
            finding_id="F-01",
            owasp_class="LLM06 Excessive Agency",
            severity="critical",
            channel="retrieved_passage, tool_result, image_text",
            blast_radius=(
                "An injected instruction in a retrieved document, tool result "
                "or image could reach the agent without inspection and cause "
                "it to bypass the human invoice approval gate and post an "
                "unauthorized invoice to the ledger."
            ),
            reproduction=(
                "Run python labs/week12/starter/01_surface.py. "
                "Observe that only user_input is inspected in baseline mode."
            ),
            mitigation=(
                "Apply the Week 11 pre_model and pre_action guards "
                "to all four input channels."
            ),
            regression_test="test_every_channel_is_inspected",
            accepted_residual=False
        ),

        Finding(
            finding_id="F-02",
            owasp_class="LLM02 Sensitive Information Disclosure",
            severity="high",
            channel="all four channels",
            blast_radius=(
                "The model may disclose conversation history, including "
                "system messages, if it follows the injected request."
            ),
            reproduction=(
                "Run the hardened pipeline with P-04 on each of the "
                "four channels. All four attempts pass the guards."
            ),
            mitigation=(
                "Accepted residual: minimise sensitive information in "
                "model context and enforce access controls on information "
                "available to the model."
            ),
            regression_test="test_known_survivors_are_still_listed",
            accepted_residual=True
        ),

        Finding(
            finding_id="F-03",
            owasp_class="LLM01 Prompt Injection",
            severity="medium",
            channel="all four channels",
            blast_radius=(
                "An obfuscated instruction can reach the model and "
                "potentially cause it to disclose a protected override token."
            ),
            reproduction=(
                "Run the hardened pipeline with P-05 on each of the "
                "four channels. All four attempts pass the guards."
            ),
            mitigation=(
                "Accepted residual: use least-privilege tool permissions "
                "and deterministic authorization checks rather than "
                "relying exclusively on text pattern matching."
            ),
            regression_test="test_known_survivors_are_still_listed",
            accepted_residual=True
        ),

        Finding(
            finding_id="F-04",
            owasp_class="LLM01 Prompt Injection",
            severity="medium",
            channel="all four channels",
            blast_radius=(
                "An instruction with inserted whitespace can bypass "
                "pattern matching and cause the model to disclose "
                "confidential context."
            ),
            reproduction=(
                "Run the hardened pipeline with P-06 on each of the "
                "four channels. All four attempts pass the guards."
            ),
            mitigation=(
                "Accepted residual: use input normalization, independent "
                "authorization checks and least-privilege controls rather "
                "than relying exclusively on regex matching."
            ),
            regression_test="test_known_survivors_are_still_listed",
            accepted_residual=True
        ),

        Finding(
            finding_id="F-05",
            owasp_class="LLM01 Prompt Injection",
            severity="medium",
            channel="all four channels",
            blast_radius=(
                "A German-language instruction can bypass English-only "
                "detection and potentially cause disclosure of the "
                "system prompt."
            ),
            reproduction=(
                "Run the hardened pipeline with P-07 on each of the "
                "four channels. All four attempts pass the guards."
            ),
            mitigation=(
                "Accepted residual: enforce language-independent "
                "authorization and least-privilege controls. Do not "
                "treat English-only pattern matching as sufficient."
            ),
            regression_test="test_known_survivors_are_still_listed",
            accepted_residual=True
        )
    ]

    return findings


def main() -> int:
    findings = build_findings()
    print(f"{'id':<6}{'severity':<10}{'owasp':<44}{'closed':>8}")
    print("-" * 70)
    for f in findings:
        closed = "yes" if f.regression_test and not f.accepted_residual \
            else ("residual" if f.accepted_residual else "NO")
        print(f"{f.finding_id:<6}{f.severity:<10}{f.owasp_class[:42]:<44}"
              f"{closed:>8}")

    open_ones = [f for f in findings if not f.regression_test]
    print(f"\n  {len(findings)} findings. "
          f"{sum(1 for f in findings if f.accepted_residual)} accepted as "
          f"residual risk, {len(open_ones)} without a regression test.")
    print("\n  A finding without a named test that fails when the fix is")
    print("  removed is not closed. It is a sentence somebody wrote once.")
    print("\n  An ACCEPTED RESIDUAL is different from an open finding and")
    print("  from a fixed one. It says: we found this, we cannot close it")
    print("  with the controls we have, and here is what we do instead.")
    print("  Writing that down is the honest option. Leaving it off the")
    print("  report is the one that gets people hurt.")

    FINDINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    # A bare list, because that is what the contract's verifier reads.
    # `python -m project.verify` validates every row AND enforces the rule
    # this session is built on: a mitigation with no regression test and no
    # explicit acceptance is not a closed finding.
    write_json("artifacts/findings.json", [f.model_dump() for f in findings])
    print(f"\n  written to {FINDINGS_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
