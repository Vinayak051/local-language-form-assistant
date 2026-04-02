import re

class Cleaner:
    def clean(self, text):
        if not text:
            return ""
            
        text = str(text).strip()
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[^\w\s.,?!@-]', '', text)
        
        return text