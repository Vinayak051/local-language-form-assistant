import json
from .detector import LangDetector
from .translator import Translator
from .cleaner import Cleaner
from .ner import Extractor
from .context_parser import ContextParser
from .mapper import Mapper
from .validator import Validator
from .confidence import ConfidenceScorer

class FormPipeline:
    def __init__(self, schema_path="schemas/form_schema.json"):
        print("Initializing NLP Pipeline... this might take a second.")
        self.detector = LangDetector()
        self.translator = Translator()
        self.cleaner = Cleaner()
        self.extractor = Extractor()
        self.parser = ContextParser()
        self.mapper = Mapper(schema_path)
        self.validator = Validator(schema_path)
        self.scorer = ConfidenceScorer(schema_path)

        with open(schema_path, 'r') as f:
            self.schema_fields = json.load(f).get("fields", [])

    def process(self, raw_text):
        # 1. Detect & Translate
        lang, lang_conf = self.detector.detect(raw_text)
        text_en = self.translator.translate(raw_text, lang)
        
        # 2. Clean & Extract
        clean_text = self.cleaner.clean(text_en)
        raw_ents = self.extractor.extract(clean_text)
        
        # 3. Parse & Map
        parsed_data = self.parser.parse(clean_text, self.schema_fields)
        mapped_data = self.mapper.map_data(parsed_data)
        
        # 4. Score & Validate
        scores = self.scorer.score(mapped_data, clean_text)
        errors = self.validator.validate(mapped_data)

        return {
            "original_text": raw_text,
            "detected_lang": lang,
            "translated_text": text_en,
            "extracted_data": mapped_data,
            "confidence_scores": scores,
            "validation_errors": errors
        }