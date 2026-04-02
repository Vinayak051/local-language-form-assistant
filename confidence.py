import json
import re

class ConfidenceScorer:
    def __init__(self, schema_path="schemas/form_schema.json"):
        with open(schema_path, 'r') as f:
            self.schema = json.load(f)
        self.fields = {f["id"]: f for f in self.schema.get("fields", [])}

    def score(self, mapped_data, text_en):
        scores = {}
        text_lower = text_en.lower()

        for f_id, val in mapped_data.items():
            if not val:
                scores[f_id] = 0.0
                continue
                
            field = self.fields[f_id]
            conf = 1.0  # Start confident

            # 1. Did it match strict regex?
            pattern = field.get("regex")
            if pattern and re.match(pattern, str(val)):
                conf = 1.0
            elif pattern:
                conf = 0.0 # Failed strict validation

            # 2. Were the schema keywords actually present in the text?
            keywords = field.get("keywords", [])
            if keywords and not any(kw in text_lower for kw in keywords):
                conf -= 0.3  # Deduct confidence if mapped without clear context

            # Keep bounds
            scores[f_id] = max(0.0, min(1.0, conf))

        return scores