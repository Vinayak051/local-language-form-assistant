import json

class Mapper:
    def __init__(self, schema_path="schemas/form_schema.json"):
        with open(schema_path, 'r') as f:
            self.schema = json.load(f)
        self.fields = self.schema.get("fields", [])

    def map_data(self, parsed_data):
        final_form = {}
        for field in self.fields:
            f_id = field["id"]
            final_form[f_id] = parsed_data.get(f_id, None)
        return final_form