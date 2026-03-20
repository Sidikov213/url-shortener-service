from __future__ import annotations


def test_create_short_link(client) -> None:
    resp = client.post("/shorten", json={"url": "https://example.com"})
    assert resp.status_code == 201

    payload = resp.json()
    short_id = payload["short_id"]
    assert 6 <= len(short_id) <= 8
    assert short_id.isalnum()


def test_redirect_increments_counter(client) -> None:
    create_resp = client.post("/shorten", json={"url": "https://example.com"})
    short_id = create_resp.json()["short_id"]

    redirect_resp_1 = client.get(f"/{short_id}", follow_redirects=False)
    assert redirect_resp_1.status_code == 302
    assert redirect_resp_1.headers["location"] == "https://example.com"

    stats_resp_1 = client.get(f"/stats/{short_id}")
    assert stats_resp_1.status_code == 200
    assert stats_resp_1.json()["click_count"] == 1

    redirect_resp_2 = client.get(f"/{short_id}", follow_redirects=False)
    assert redirect_resp_2.status_code == 302

    stats_resp_2 = client.get(f"/stats/{short_id}")
    assert stats_resp_2.status_code == 200
    assert stats_resp_2.json()["click_count"] == 2


def test_stats_endpoint(client) -> None:
    create_resp = client.post("/shorten", json={"url": "https://example.com"})
    short_id = create_resp.json()["short_id"]

    stats_resp = client.get(f"/stats/{short_id}")
    assert stats_resp.status_code == 200

    payload = stats_resp.json()
    assert payload["original_url"] == "https://example.com"
    assert payload["click_count"] == 0
    assert "created_at" in payload
    assert isinstance(payload["created_at"], str)

