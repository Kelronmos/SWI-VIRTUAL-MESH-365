import unittest

from swi_governance.security_maze import (
    AdmissionRequest,
    evaluate_admission,
    decision_record,
    FAILURE_SEQUENCE,
    REQUIRED_CHECKS,
)


def valid_request(**overrides):
    values = {
        "node_id": "ANDROID-001",
        "workflow_id": "WF-SIM-001",
        "action_id": "ACTION-TEST-001",
        "branch": "sandbox/mesh-admission-test",
        "environment": "SWI_SANDBOX",
        "mode": "SIMULATION",
        "external_network_access": False,
        "consequential_execution": False,
        "production_authorized": False,
    }
    values.update({key: True for key in REQUIRED_CHECKS})
    values.update(overrides)
    return AdmissionRequest(**values)


class SecurityMazeTests(unittest.TestCase):

    def test_all_checks_pass_without_releasing_token(self):
        result = evaluate_admission(valid_request())
        self.assertEqual(result.state, "ADMISSION_VALIDATED")
        self.assertFalse(result.token_release_eligible)
        self.assertFalse(result.token_released)
        self.assertFalse(result.accountability_transfer)
        self.assertFalse(result.production_authorized)

    def test_missing_check_halts(self):
        result = evaluate_admission(
            valid_request(evidence_sufficient=None)
        )
        self.assertFalse(result.token_release_eligible)
        self.assertFalse(result.accountability_transfer)
        self.assertIn("evidence_sufficient", result.failed_checks)
        self.assertEqual(result.state_sequence, FAILURE_SEQUENCE)

    def test_unknown_is_not_true(self):
        result = evaluate_admission(
            valid_request(runtime_match="UNKNOWN")
        )
        self.assertIn("runtime_match", result.failed_checks)

    def test_truthy_integer_does_not_pass(self):
        result = evaluate_admission(
            valid_request(human_agreement=1)
        )
        self.assertIn("human_agreement", result.failed_checks)

    def test_wrong_branch_is_rejected(self):
        result = evaluate_admission(
            valid_request(branch="feature/not-a-sandbox")
        )
        self.assertIn("sandbox_confinement", result.failed_checks)

    def test_wrong_environment_is_rejected(self):
        result = evaluate_admission(
            valid_request(environment="PRODUCTION")
        )
        self.assertIn("sandbox_confinement", result.failed_checks)

    def test_network_access_is_rejected(self):
        result = evaluate_admission(
            valid_request(external_network_access=True)
        )
        self.assertIn("sandbox_confinement", result.failed_checks)

    def test_consequential_execution_is_rejected(self):
        result = evaluate_admission(
            valid_request(consequential_execution=True)
        )
        self.assertIn("sandbox_confinement", result.failed_checks)

    def test_unbound_human_authority_is_rejected(self):
        result = evaluate_admission(
            valid_request(human_authority_bound=False)
        )
        self.assertIn("human_authority_bound", result.failed_checks)

    def test_receiving_authority_must_accept(self):
        result = evaluate_admission(
            valid_request(receiving_authority_accepted=False)
        )
        self.assertIn(
            "receiving_authority_accepted", result.failed_checks
        )

    def test_human_agreement_is_mandatory(self):
        result = evaluate_admission(
            valid_request(human_agreement=False)
        )
        self.assertIn("human_agreement", result.failed_checks)

    def test_cancellation_is_terminal_for_attempt(self):
        result = evaluate_admission(
            valid_request(cancel_requested=True)
        )
        self.assertEqual(result.state, "CANCELLED")
        self.assertFalse(result.token_release_eligible)
        self.assertFalse(result.token_released)
        self.assertFalse(result.accountability_transfer)

    def test_all_mandatory_checks_are_individually_enforced(self):
        for check in REQUIRED_CHECKS:
            with self.subTest(check=check):
                result = evaluate_admission(valid_request(**{check: False}))
                self.assertIn(check, result.failed_checks)
                self.assertFalse(result.token_release_eligible)

    def test_missing_identifiers_are_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_admission(valid_request(action_id=""))

    def test_wrong_request_type_is_rejected(self):
        with self.assertRaises(TypeError):
            evaluate_admission({})


    def test_decision_record_preserves_non_authority_flags(self):
        record = decision_record(evaluate_admission(valid_request()))
        self.assertEqual(record["state"], "ADMISSION_VALIDATED")
        self.assertFalse(record["token_release_eligible"])
        self.assertFalse(record["token_released"])
        self.assertFalse(record["accountability_transfer"])
        self.assertFalse(record["production_authorized"])
        self.assertIsInstance(record["state_sequence"], list)
        self.assertIsInstance(record["failed_checks"], list)

    def test_governance_module_has_no_direct_control_or_io_imports(self):
        import ast
        from pathlib import Path

        tree = ast.parse(
            Path("swi_governance/security_maze.py").read_text()
        )
        allowed_imports = {"dataclasses", "typing"}
        forbidden_calls = {"__import__", "eval", "exec", "open"}

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertIn(alias.name, allowed_imports)
            elif isinstance(node, ast.ImportFrom):
                self.assertIn(node.module, allowed_imports)
            elif isinstance(node, ast.Call):
                name = (
                    node.func.id
                    if isinstance(node.func, ast.Name)
                    else None
                )
                self.assertNotIn(name, forbidden_calls)


if __name__ == "__main__":
    unittest.main()
