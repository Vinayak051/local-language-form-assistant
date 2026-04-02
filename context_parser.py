import spacy
import re

# ---------------------------------------------------------------------------
# Occupation keyword → enum value mapping
# ---------------------------------------------------------------------------
OCCUPATION_MAP = {
    'Farmer':       ['farmer', 'farming', 'agriculture', 'kisan', 'cultivat', 'kisaan'],
    'Salaried':     ['salaried', 'employee', 'office', 'working in', 'employed'],
    'Self-Employed':['self-employed', 'self employed', 'freelance', 'own business',
                     'proprietor', 'contractor', 'own shop'],
    'Business':     ['business', 'businessman', 'trade', 'merchant', 'shop owner', 'trader'],
    'Student':      ['student', 'studying', 'school', 'college', 'university'],
    'Unemployed':   ['unemployed', 'no job', 'not working', 'jobless', 'without job'],
}

# Pre-compiled regex patterns
_RE_AADHAAR      = re.compile(r'\b\d{12}\b')
_RE_PAN          = re.compile(r'\b[A-Za-z]{5}\d{4}[A-Za-z]{1}\b')
_RE_PINCODE      = re.compile(r'\b\d{6}\b')
_RE_IFSC         = re.compile(r'\b[A-Za-z]{4}0[A-Za-z0-9]{6}\b', re.IGNORECASE)
_RE_ACCOUNT      = re.compile(r'\b\d{9,18}\b')
_RE_PHONE        = re.compile(r'\b[6-9]\d{9}\b')

# Income: optional ₹/Rs/INR prefix, numeric part, optional lakh/k suffix
_RE_INCOME       = re.compile(
    r'(?:₹|Rs\.?|INR)\s*([\d,]+(?:\.\d+)?)\s*(?:lakh|lac|lakhs|lacs|k|thousand)?'
    r'|'
    r'([\d,]+(?:\.\d+)?)\s*(?:lakh|lac|lakhs|lacs)\b',
    re.IGNORECASE
)

# Dependents: "3 dependents", "3 children", "have 2 family members"
_RE_DEPENDENTS   = re.compile(
    r'(\d+)\s+(?:dependent[s]?|dependant[s]?|child(?:ren)?|family\s+member[s]?|member[s]?)',
    re.IGNORECASE
)
_RE_DEPENDENTS2  = re.compile(
    r'(?:dependent[s]?|dependant[s]?|family)\s+(?:of\s+|are\s+|is\s+)?(\d+)',
    re.IGNORECASE
)

# Employer / Farm name — capture text after anchor phrase
_RE_EMPLOYER     = re.compile(
    r'(?:works?\s+(?:at|for)|employed\s+(?:at|by|in)|working\s+(?:at|for|in)|company\s+(?:is|named?)|employer\s+is)\s+([A-Z][A-Za-z\s&.,]+?)(?:\.|,|$)',
    re.IGNORECASE
)
_RE_FARM         = re.compile(
    r'(?:farm|farmstead|estate)\s+(?:named?|called|is)\s+([A-Z][A-Za-z\s&.,]+?)(?:\.|,|$)',
    re.IGNORECASE
)

# Father / Mother name
_RE_FATHER       = re.compile(
    r'(?:father(?:\'s)?\s+(?:name\s+)?(?:is\s+)?|s[/\\]o\s+|son\s+of\s+|daughter\s+of\s+|d[/\\]o\s+|w[/\\]o\s+)([A-Z][A-Za-z\s]+?)(?:\.|,|$)',
    re.IGNORECASE
)
_RE_MOTHER       = re.compile(
    r'(?:mother(?:\'s)?\s+(?:name\s+)?(?:is\s+)?|m[/\\]o\s+|mom\s+is\s+|maa\s+is\s+)([A-Z][A-Za-z\s]+?)(?:\.|,|$)',
    re.IGNORECASE
)


class ContextParser:
    def __init__(self, model="en_core_web_sm"):
        self.nlp = spacy.load(model)

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------
    def parse(self, text, schema_fields):
        doc = self.nlp(text)
        context_data = {}

        # Run full-text regex passes for fields that don't need sentence context
        self._extract_global_patterns(text, context_data)

        for sent in doc.sents:
            s_lower = sent.text.lower()

            for field in schema_fields:
                f_id    = field["id"]
                f_type  = field["type"]
                keywords = field.get("keywords", [])

                # Skip if already extracted
                if f_id in context_data:
                    continue

                if not any(kw in s_lower for kw in keywords):
                    continue

                # --- REGEX-FIRST FIELDS ---
                if f_id == "aadhaar_number":
                    m = _RE_AADHAAR.search(sent.text)
                    if m: context_data[f_id] = m.group(); continue

                if f_id == "pan_number":
                    m = _RE_PAN.search(sent.text)
                    if m: context_data[f_id] = m.group().upper(); continue

                if f_id == "pincode":
                    m = _RE_PINCODE.search(sent.text)
                    if m: context_data[f_id] = m.group(); continue

                if f_id == "ifsc_code":
                    m = _RE_IFSC.search(sent.text)
                    if m: context_data[f_id] = m.group().upper(); continue

                if f_id == "account_number":
                    m = _RE_ACCOUNT.search(sent.text)
                    if m: context_data[f_id] = m.group(); continue

                if f_id == "phone_number":
                    m = _RE_PHONE.search(sent.text)
                    if m: context_data[f_id] = m.group(); continue

                # --- NEW: OCCUPATION ---
                if f_id == "occupation_type":
                    for occ_label, occ_kws in OCCUPATION_MAP.items():
                        if any(kw in s_lower for kw in occ_kws):
                            context_data[f_id] = occ_label
                            break
                    continue

                # --- NEW: ANNUAL INCOME ---
                if f_id == "annual_income":
                    m = _RE_INCOME.search(sent.text)
                    if m:
                        raw = (m.group(1) or m.group(2) or "").replace(",", "")
                        # Normalise lakh suffix
                        suffix = sent.text[m.start():m.end()].lower()
                        val = float(raw) if raw else 0
                        if any(s in suffix for s in ("lakh", "lac")):
                            val *= 100000
                        context_data[f_id] = str(int(val)) if val else raw
                    continue

                # --- NEW: EMPLOYER / FARM NAME ---
                if f_id == "employer_farm_name":
                    m = _RE_EMPLOYER.search(sent.text) or _RE_FARM.search(sent.text)
                    if m: context_data[f_id] = m.group(1).strip(); continue

                # --- NEW: FATHER NAME ---
                if f_id == "father_name":
                    m = _RE_FATHER.search(sent.text)
                    if m: context_data[f_id] = m.group(1).strip().title(); continue

                # --- NEW: MOTHER NAME ---
                if f_id == "mother_name":
                    m = _RE_MOTHER.search(sent.text)
                    if m: context_data[f_id] = m.group(1).strip().title(); continue

                # --- NEW: NUM DEPENDENTS ---
                if f_id == "num_dependents":
                    m = _RE_DEPENDENTS.search(sent.text) or _RE_DEPENDENTS2.search(sent.text)
                    if m:
                        # group(1) for pattern1, group(1) for pattern2
                        context_data[f_id] = m.group(1)
                    continue

                # --- STANDARD NER FALLBACK ---
                for ent in sent.ents:
                    if f_id == "gender" and ent.text.lower() in ["male", "female", "man", "woman"]:
                        context_data[f_id] = ent.text.capitalize()
                    elif f_type == "PERSON" and ent.label_ in ["PERSON", "ORG", "GPE"]:
                        context_data[f_id] = ent.text
                    elif f_type == "GPE" and ent.label_ in ["GPE", "LOC"]:
                        context_data[f_id] = ent.text
                    elif ent.label_ == f_type:
                        context_data[f_id] = ent.text

        return context_data

    # ------------------------------------------------------------------
    # Full-text passes that work across sentences
    # ------------------------------------------------------------------
    def _extract_global_patterns(self, text, context_data):
        """Run patterns that may span sentence boundaries or need the full text."""
        if "num_dependents" not in context_data:
            m = _RE_DEPENDENTS.search(text) or _RE_DEPENDENTS2.search(text)
            if m:
                context_data["num_dependents"] = m.group(1)

        if "father_name" not in context_data:
            m = _RE_FATHER.search(text)
            if m:
                context_data["father_name"] = m.group(1).strip().title()

        if "mother_name" not in context_data:
            m = _RE_MOTHER.search(text)
            if m:
                context_data["mother_name"] = m.group(1).strip().title()

        if "employer_farm_name" not in context_data:
            m = _RE_EMPLOYER.search(text) or _RE_FARM.search(text)
            if m:
                context_data["employer_farm_name"] = m.group(1).strip()