"""Malformed and hostile request bodies must get a clean 4xx, never a 500.

Regression tests for GitHub issue #48 (Sentry CUSHLABS-RESUME-TAILOR-2..5): a
scanner sent non-string fields and unparseable bodies to /api/analyze, which
crashed on .strip() and reported to Sentry as errors.
"""

import json

import pytest

from app import limiter


VALID_JOB = "A" * 100
VALID_RESUME = "A" * 200


@pytest.mark.parametrize("bad_value", [{"a": "1"}, 42, ["x"], None, True])
def test_non_string_resume_is_400(client, bad_value):
    response = client.post(
        "/api/analyze",
        data=json.dumps({"resume": bad_value, "job_description": VALID_JOB}),
        content_type="application/json",
    )
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "ANALYZE_RESUME_REQUIRED"


@pytest.mark.parametrize("bad_value", [{"a": "1"}, 42, ["x"], None, False])
def test_non_string_job_description_is_400(client, bad_value):
    response = client.post(
        "/api/analyze",
        data=json.dumps({"resume": VALID_RESUME, "job_description": bad_value}),
        content_type="application/json",
    )
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "ANALYZE_JOB_REQUIRED"


def test_exact_scanner_payload_is_400(client):
    """The body seen in Sentry on 2026-12-02."""
    response = client.post(
        "/api/analyze",
        data=json.dumps({"resume": {"a": "1"}, "job_description": None}),
        content_type="application/json",
    )
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "ANALYZE_RESUME_REQUIRED"


def test_unparseable_json_is_400(client):
    response = client.post(
        "/api/analyze",
        data="{not json",
        content_type="application/json",
    )
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "ANALYZE_NO_DATA"


def test_wrong_content_type_is_400(client):
    response = client.post(
        "/api/analyze",
        data="resume=x&job_description=y",
        content_type="application/x-www-form-urlencoded",
    )
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "ANALYZE_NO_DATA"


@pytest.mark.parametrize("body", ["[1, 2]", '"a string"', "42", "null"])
def test_json_that_is_not_an_object_is_400(client, body):
    response = client.post(
        "/api/analyze", data=body, content_type="application/json"
    )
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "ANALYZE_NO_DATA"


def test_malformed_body_is_not_logged_as_error(client, caplog):
    """logger.error/exception is what Sentry's logging integration captures."""
    with caplog.at_level("ERROR"):
        client.post("/api/analyze", data="{not json", content_type="application/json")
        client.post(
            "/api/analyze",
            data=json.dumps({"resume": {"a": "1"}, "job_description": None}),
            content_type="application/json",
        )
    assert [r for r in caplog.records if r.levelname in ("ERROR", "CRITICAL")] == []


def test_unknown_route_returns_json_404(client):
    response = client.get("/api/does-not-exist")
    assert response.status_code == 404
    assert response.get_json()["error_code"] == "HTTP_404"


def test_wrong_method_returns_json_405(client):
    response = client.get("/api/analyze")
    assert response.status_code == 405
    assert response.get_json()["error_code"] == "HTTP_405"


def test_checkout_with_malformed_body_does_not_500(client):
    response = client.post(
        "/api/checkout/create-session",
        data="{not json",
        content_type="application/json",
    )
    assert response.status_code < 500


def test_checkout_with_non_string_fields_does_not_500(client):
    response = client.post(
        "/api/checkout/create-session",
        data=json.dumps({"priceId": {"a": 1}, "billingPeriod": ["x"], "email": 5}),
        content_type="application/json",
    )
    assert response.status_code < 500


class TestRateLimitIdentity:
    """The limiter must key on the real client, not the Docker gateway."""

    @pytest.fixture(autouse=True)
    def enable_limiter(self):
        limiter.enabled = True
        limiter.reset()
        yield
        limiter.reset()
        limiter.enabled = False

    def _post(self, client, ip):
        return client.post(
            "/api/analyze",
            data=json.dumps({"resume": "", "job_description": ""}),
            content_type="application/json",
            headers={"X-Forwarded-For": ip},
            environ_base={"REMOTE_ADDR": "172.18.0.1"},
        )

    def test_one_client_is_limited(self, client):
        statuses = [self._post(client, "203.0.113.10").status_code for _ in range(6)]
        assert statuses[:5] == [400] * 5
        assert statuses[5] == 429
        assert self._post(client, "203.0.113.10").get_json()["error_code"] == "RATE_LIMITED"

    def test_other_clients_are_not_affected(self, client):
        for _ in range(6):
            self._post(client, "203.0.113.10")
        assert self._post(client, "198.51.100.20").status_code == 400

    def test_analyze_has_a_daily_cap_per_ip(self, client, monkeypatch):
        """Rotating the User-Agent must not escape the daily cost ceiling."""
        import time as real_time
        import types

        import limits.storage.memory
        import limits.strategies

        # Drive the limiter's clock forward instead of sleeping.
        clock = [real_time.time()]
        fake_time = types.SimpleNamespace(time=lambda: clock[0])
        monkeypatch.setattr(limits.storage.memory, "time", fake_time)
        monkeypatch.setattr(limits.strategies, "time", fake_time)

        statuses = []
        for i in range(31):
            clock[0] += 61  # step past the per-minute window each time
            statuses.append(
                client.post(
                    "/api/analyze",
                    data=json.dumps({"resume": "", "job_description": ""}),
                    content_type="application/json",
                    headers={"X-Forwarded-For": "203.0.113.50", "User-Agent": f"bot-{i}"},
                ).status_code
            )
        assert statuses[:30] == [400] * 30
        assert statuses[30] == 429

    def test_checkout_is_rate_limited(self, client):
        """Default limit is 50/hour. Before this fix the whole Stripe blueprint
        was exempt, so browser-facing checkout had no limit at all."""
        statuses = [
            client.post(
                "/api/checkout/create-session",
                data="{}",
                content_type="application/json",
                headers={"X-Forwarded-For": "203.0.113.30"},
            ).status_code
            for _ in range(51)
        ]
        assert 429 not in statuses[:50]
        assert statuses[50] == 429

    def test_stripe_webhook_is_exempt(self, client):
        statuses = {
            client.post(
                "/api/stripe/webhook",
                data="{}",
                content_type="application/json",
                headers={"X-Forwarded-For": "203.0.113.40"},
            ).status_code
            for _ in range(51)
        }
        assert 429 not in statuses
