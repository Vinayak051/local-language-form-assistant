from deep_translator import GoogleTranslator

class Translator:
    def __init__(self):
        self.engine = GoogleTranslator(source='auto', target='en')

    def translate(self, text, lang):
        if lang == 'en':
            return text
            
        try:
            return self.engine.translate(text)
        except:
            return text