import spacy

class Extractor:
    def __init__(self, model="en_core_web_sm"):
        self.nlp = spacy.load(model)

    def extract(self, text):
        if not text:
            return {}

        doc = self.nlp(text)
        ents = {}

        for ent in doc.ents:
            label = ent.label_
            if label not in ents:
                ents[label] = []
            if ent.text not in ents[label]:  # avoid duplicates
                ents[label].append(ent.text)

        return ents