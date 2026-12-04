"""Compare existing and optimized deployment outputs; both need PubChem access."""
import json
import sys
from urllib.request import Request, urlopen

baseline, candidate = sys.argv[1:3]
def post(base, path, body):
    req = Request(base + "/api/" + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=300) as response:
        return json.load(response)

for drug, food in [("Simvastatin", "Quercetin"), ("Tetracycline", "Calcium"), ("Caffeine", "Ascorbic Acid")]:
    body = {"drug_name": drug, "food_name": food}
    a, b = [post(base, "predict_interaction", body) for base in [baseline, candidate]]
    for key in ["interaction", "cyp", "explanation", "similarity"]:
        assert a[key] == b[key], (drug, food, key)
    assert a["drug"]["top_features"] == b["drug"]["top_features"]
    print("Identical prediction, probabilities, risk and SHAP:", drug, food, flush=True)
body = {"drug_name": "Simvastatin", "food_name": "Grapefruit"}
a, b = [post(base, "predict_whole_food", body) for base in [baseline, candidate]]
assert a == b
print("Identical whole-food output", flush=True)
body = {"drug_name": "Simvastatin", "top_k": 5}
a, b = [post(base, "alternatives", body) for base in [baseline, candidate]]
assert a == b
print("Identical alternatives sampling and ranking", flush=True)
