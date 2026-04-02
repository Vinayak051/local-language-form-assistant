import fasttext

class LangDetector:
    def __init__(self, model_path="models/lid.176.bin"):
        self.model = fasttext.load_model(model_path)

    def detect(self, text):
        text = text.replace("\n", " ").strip()
        if not text:
            return "unknown", 0.0

        preds = self.model.predict(text, k=1)
        lang = preds[0][0].replace("__label__", "")
        conf = float(preds[1][0])

        return lang, conf