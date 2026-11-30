ANALYSIS = {"method": "HPLC", "analyte": "Caffeine", "unit": "mg/L"}


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_get_sample(client):
    created = client.post(
        "/samples", json={"code": "S-001", "name": "Tap water", "material": "water"}
    )
    assert created.status_code == 201
    body = created.json()
    assert body["status"] == "received"

    fetched = client.get(f"/samples/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["code"] == "S-001"


def test_duplicate_code_returns_409(client, sample):
    response = client.post(
        "/samples", json={"code": "S-001", "name": "Other", "material": "water"}
    )
    assert response.status_code == 409


def test_empty_code_returns_422(client):
    response = client.post(
        "/samples", json={"code": "", "name": "Tap water", "material": "water"}
    )
    assert response.status_code == 422


def test_unknown_sample_returns_404(client):
    assert client.get("/samples/999").status_code == 404


def test_filter_samples_by_status(client, sample):
    client.post("/samples", json={"code": "S-002", "name": "Juice", "material": "food"})
    client.patch("/samples/2", json={"status": "rejected"})

    rejected = client.get("/samples", params={"status": "rejected"}).json()
    assert [s["code"] for s in rejected] == ["S-002"]


def test_patch_changes_only_sent_fields(client, sample):
    response = client.patch(f"/samples/{sample['id']}", json={"notes": "Cold storage"})
    body = response.json()
    assert body["notes"] == "Cold storage"
    assert body["name"] == "Tap water"  # not touched


def test_full_flow_sample_becomes_done(client, sample):
    sid = sample["id"]

    # Adding an analysis moves the sample to in_progress
    analysis = client.post(f"/samples/{sid}/analyses", json=ANALYSIS).json()
    assert analysis["status"] == "pending"
    assert client.get(f"/samples/{sid}").json()["status"] == "in_progress"

    # Setting the result completes the analysis and the sample
    result = client.put(f"/analyses/{analysis['id']}/result", json={"result_value": 12.5})
    assert result.status_code == 200
    assert result.json()["status"] == "completed"
    assert result.json()["result_value"] == 12.5
    assert client.get(f"/samples/{sid}").json()["status"] == "done"


def test_sample_not_done_until_all_analyses_completed(client, sample):
    sid = sample["id"]
    first = client.post(f"/samples/{sid}/analyses", json=ANALYSIS).json()
    client.post(f"/samples/{sid}/analyses", json={**ANALYSIS, "analyte": "Nitrate"})

    client.put(f"/analyses/{first['id']}/result", json={"result_value": 1.0})
    assert client.get(f"/samples/{sid}").json()["status"] == "in_progress"


def test_new_analysis_reopens_done_sample(client, sample):
    sid = sample["id"]
    analysis = client.post(f"/samples/{sid}/analyses", json=ANALYSIS).json()
    client.put(f"/analyses/{analysis['id']}/result", json={"result_value": 1.0})
    assert client.get(f"/samples/{sid}").json()["status"] == "done"

    client.post(f"/samples/{sid}/analyses", json={**ANALYSIS, "analyte": "Nitrate"})
    assert client.get(f"/samples/{sid}").json()["status"] == "in_progress"


def test_cannot_add_analysis_to_rejected_sample(client, sample):
    sid = sample["id"]
    client.patch(f"/samples/{sid}", json={"status": "rejected"})
    response = client.post(f"/samples/{sid}/analyses", json=ANALYSIS)
    assert response.status_code == 409


def test_cannot_set_result_twice(client, sample):
    analysis = client.post(f"/samples/{sample['id']}/analyses", json=ANALYSIS).json()
    url = f"/analyses/{analysis['id']}/result"
    assert client.put(url, json={"result_value": 1.0}).status_code == 200
    assert client.put(url, json={"result_value": 2.0}).status_code == 409


def test_delete_sample_deletes_its_analyses(client, sample):
    sid = sample["id"]
    analysis = client.post(f"/samples/{sid}/analyses", json=ANALYSIS).json()

    assert client.delete(f"/samples/{sid}").status_code == 204
    assert client.get(f"/samples/{sid}").status_code == 404
    assert client.put(
        f"/analyses/{analysis['id']}/result", json={"result_value": 1.0}
    ).status_code == 404
