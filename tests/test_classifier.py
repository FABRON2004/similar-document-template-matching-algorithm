from fastapi.testclient import TestClient

from app.classifier import classify
from app.main import app

SAMPLES = {
    "business": "Proposal for warehouse automation. Our firm will deliver the project in 14 weeks. Fees: fixed price with 30% advance, vendor responsibilities, contract terms and a client review of milestones.",
    "education": "Grade card for the 5th semester. Subjects with credits and grade points: Computer Networks 4 credits, Database Management 4 credits. SGPA 8.45. Class teacher and principal signature.",
    "financial": "Consolidated balance sheet. Total assets 5,084,700. Current liabilities 902,100. Long-term borrowings 1,450,000. Shareholders equity 2,732,600. Net income and cash flow statement.",
    "medical": "Patient presented with chest pain and shortness of breath. History of hypertension. ECG performed, started on aspirin, admitted for monitoring. Discharge medications and follow up.",
}


def test_classifier_picks_right_category():
    for label, text in SAMPLES.items():
        assert classify(text)["top"] == label


def test_probabilities_sum_to_one():
    total = sum(r["probability"] for r in classify(SAMPLES["business"])["results"])
    assert abs(total - 1.0) < 0.01


def test_classify_endpoint():
    client = TestClient(app)
    r = client.post("/api/categories/classify", json={"text": SAMPLES["medical"]})
    assert r.status_code == 200 and r.json()["top"] == "medical"
    assert client.post("/api/categories/classify", json={"text": "  "}).status_code == 422


def test_classify_file_business_template():
    client = TestClient(app)
    text = open("business_sample.txt").read().encode()
    r = client.post("/api/categories/classify-file", files={"file": ("business.txt", text)})
    assert r.status_code == 200
    body = r.json()
    assert body["top"] == "business" and body["results"][0]["probability"] > 0.8
