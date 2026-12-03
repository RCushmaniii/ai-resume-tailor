"""Signed-in analyses: sign-in required, profile created on first use,
credits reserved atomically and refunded on failure, and nothing the user
submitted is stored. Database, Clerk and OpenAI are mocked."""

import json

import pytest

import app as app_module

RESUME = "A" * 250
JOB = "B" * 150


@pytest.fixture
def signed_in(monkeypatch):
    """A valid Clerk token for user_test, an in-memory profile store, and a
    stubbed analysis engine. Returns a dict the tests can inspect."""
    state = {
        "profiles": {},
        "reserve_calls": 0,
        "refund_calls": 0,
        "clerk_lookups": 0,
        "analysis": {"score": 72, "match_score": 72},
    }

    monkeypatch.setattr(app_module, "_validate_clerk_token", lambda token: {"id": "user_test"} if token == "good" else None)

    def get_profile(user_id):
        return state["profiles"].get(user_id)

    def ensure_profile(user_id, email=None, full_name=None, avatar_url=None):
        state["profiles"].setdefault(user_id, {
            "id": user_id, "email": email, "subscription_tier": "free",
            "analyses_used_this_period": 0, "analyses_limit": 3, "analyses_reset_date": None,
        })
        return state["profiles"][user_id]

    def reserve(user_id):
        state["reserve_calls"] += 1
        p = state["profiles"][user_id]
        if p["analyses_used_this_period"] >= p["analyses_limit"]:
            return None
        p["analyses_used_this_period"] += 1
        return {"analyses_used_this_period": p["analyses_used_this_period"], "analyses_limit": p["analyses_limit"]}

    def refund(user_id):
        state["refund_calls"] += 1
        p = state["profiles"][user_id]
        p["analyses_used_this_period"] = max(0, p["analyses_used_this_period"] - 1)

    def fetch_clerk_user(user_id):
        state["clerk_lookups"] += 1
        return {"email": "test@example.com", "full_name": "Test User", "avatar_url": None}

    monkeypatch.setattr(app_module, "get_profile", get_profile)
    monkeypatch.setattr(app_module, "ensure_profile", ensure_profile)
    monkeypatch.setattr(app_module, "reserve_analysis_credit", reserve)
    monkeypatch.setattr(app_module, "refund_analysis_credit", refund)
    monkeypatch.setattr(app_module, "_fetch_clerk_user", fetch_clerk_user)
    monkeypatch.setattr(app_module, "analyze_resume", lambda r, j: dict(state["analysis"]))
    return state


def _analyze(client, token="good"):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return client.post(
        "/api/analyze",
        data=json.dumps({"resume": RESUME, "job_description": JOB}),
        content_type="application/json",
        headers=headers,
    )


def test_first_request_creates_profile_with_free_limit(client, signed_in):
    response = _analyze(client)
    assert response.status_code == 200
    body = response.get_json()
    assert signed_in["clerk_lookups"] == 1
    assert signed_in["profiles"]["user_test"]["email"] == "test@example.com"
    assert (body["credits_total"], body["credits_used"], body["credits_remaining"]) == (3, 1, 2)


def test_existing_profile_is_not_looked_up_again(client, signed_in):
    _analyze(client)
    _analyze(client)
    assert signed_in["clerk_lookups"] == 1


def test_fourth_analysis_is_refused_with_429(client, signed_in):
    statuses = [_analyze(client).status_code for _ in range(4)]
    assert statuses == [200, 200, 200, 429]
    body = _analyze(client).get_json()
    assert body["error_code"] == "ANALYZE_CREDITS_EXCEEDED_REGISTERED"
    assert body["credits_remaining"] == 0


def test_engine_error_payload_refunds_the_credit(client, signed_in):
    signed_in["analysis"] = {"error": "Analysis failed: upstream", "score": 0}
    response = _analyze(client)
    assert response.status_code == 502
    assert response.get_json()["error_code"] == "ANALYSIS_FAILED"
    assert signed_in["refund_calls"] == 1
    assert signed_in["profiles"]["user_test"]["analyses_used_this_period"] == 0


def test_engine_exception_refunds_the_credit(client, signed_in, monkeypatch):
    def boom(r, j):
        raise RuntimeError("openai down")

    monkeypatch.setattr(app_module, "analyze_resume", boom)
    response = _analyze(client)
    assert response.status_code == 500
    assert signed_in["refund_calls"] == 1
    assert signed_in["profiles"]["user_test"]["analyses_used_this_period"] == 0


def test_submitted_text_is_never_written_to_the_database(client, signed_in, monkeypatch):
    import database

    def must_not_be_called(*args, **kwargs):
        raise AssertionError("resume text must not be stored")

    monkeypatch.setattr(database, "save_analysis_with_credit", must_not_be_called)
    assert _analyze(client).status_code == 200
    assert not hasattr(app_module, "save_analysis_with_credit")


@pytest.mark.parametrize("auth", [None, "forged"])
def test_unauthenticated_requests_get_401_and_never_reach_openai(client, signed_in, monkeypatch, auth):
    def must_not_run(r, j):
        raise AssertionError("OpenAI must not be called without a valid sign-in")

    monkeypatch.setattr(app_module, "analyze_resume", must_not_run)
    response = _analyze(client, token=auth)
    assert response.status_code == 401
    assert response.get_json()["error_code"] == "AUTH_REQUIRED"
    assert signed_in["reserve_calls"] == 0
