from fastapi import HTTPException
from backend.services.pipeline_service import process_text
import json
import os

def handle_process_text(request_data):
    try:
        return process_text(request_data.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------------------------------------------------------------------------
# Page prompts — 6 languages × 5 input pages
# ---------------------------------------------------------------------------
_PROMPTS = {
    "identity": {
        "en": "Please provide your full name, date of birth, gender, 12-digit Aadhaar number, and PAN number.",
        "hi": "कृपया अपना पूरा नाम, जन्म तिथि, लिंग, 12-अंकों का आधार नंबर और पैन नंबर बताएं।",
        "ta": "உங்கள் முழு பெயர், பிறந்த தேதி, பாலினம், 12 இலக்க ஆதார் எண் மற்றும் பான் எண்ணை வழங்கவும்.",
        "bn": "আপনার পূর্ণ নাম, জন্ম তারিখ, লিঙ্গ, ১২-সংখ্যার আধার নম্বর এবং প্যান নম্বর প্রদান করুন।",
        "mr": "कृपया आपले पूर्ण नाव, जन्मतारीख, लिंग, १२-अंकी आधार क्रमांक आणि पॅन नंबर द्या।",
        "te": "దయచేసి మీ పూర్తి పేరు, పుట్టిన తేదీ, లింగం, 12-అంకెల ఆధార్ నంబర్ మరియు పాన్ నంబర్ అందించండి.",
    },
    "contact": {
        "en": "Please share your 10-digit mobile number, village or city name, district, state, and 6-digit pincode.",
        "hi": "कृपया अपना 10-अंकों का मोबाइल नंबर, गाँव या शहर, जिला, राज्य और 6-अंकों का पिनकोड बताएं।",
        "ta": "உங்கள் 10 இலக்க மொபைல் எண், கிராமம் அல்லது நகரம், மாவட்டம், மாநிலம் மற்றும் 6 இலக்க பின்கோடை தெரிவிக்கவும்.",
        "bn": "আপনার ১০-সংখ্যার মোবাইল নম্বর, গ্রাম বা শহরের নাম, জেলা, রাজ্য এবং ৬-সংখ্যার পিনকোড জানান।",
        "mr": "कृपया आपला १०-अंकी मोबाइल नंबर, गाव किंवा शहर, जिल्हा, राज्य आणि ६-अंकी पिनकोड सांगा।",
        "te": "దయచేసి మీ 10-అంకెల మొబైల్ నంబర్, గ్రామం లేదా నగరం, జిల్లా, రాష్ట్రం మరియు 6-అంకెల పిన్‌కోడ్ తెలియజేయండి.",
    },
    "occupation": {
        "en": "Tell us your occupation type (Farmer, Salaried, Self-Employed, Business, Student, or Unemployed), your annual income, and the name of your employer or farm.",
        "hi": "कृपया अपना व्यवसाय प्रकार (किसान, वेतनभोगी, स्व-रोजगार, व्यवसाय, छात्र या बेरोजगार), वार्षिक आय और नियोक्ता/खेत का नाम बताएं।",
        "ta": "உங்கள் தொழில் வகை (விவசாயி, ஊதியம் பெறுபவர், சுய-தொழில், வணிகம், மாணவர் அல்லது வேலையில்லாதவர்), வருடாந்திர வருவாய் மற்றும் முதலாளி/பண்ணை பெயரைத் தெரிவிக்கவும்.",
        "bn": "আপনার পেশার ধরন (কৃষক, বেতনভোগী, স্ব-নিযুক্ত, ব্যবসা, ছাত্র বা বেকার), বার্ষিক আয় এবং নিয়োগকর্তা বা খামারের নাম জানান।",
        "mr": "कृपया आपला व्यवसायाचा प्रकार (शेतकरी, वेतनधारी, स्वयंरोजगार, व्यवसाय, विद्यार्थी किंवा बेरोजगार), वार्षिक उत्पन्न आणि नियोक्ता/शेताचे नाव सांगा।",
        "te": "మీ వృత్తి రకం (రైతు, జీతగాడు, స్వయం-ఉద్యోగి, వ్యాపారి, విద్యార్థి లేదా నిరుద్యోగి), వార్షిక ఆదాయం మరియు యజమాని/పొలం పేరు తెలియజేయండి.",
    },
    "family": {
        "en": "Please share your father's name, mother's name, and the number of dependents in your household.",
        "hi": "कृपया अपने पिता का नाम, माता का नाम और परिवार में आश्रितों की संख्या बताएं।",
        "ta": "உங்கள் தந்தையின் பெயர், தாயின் பெயர் மற்றும் குடும்பத்தில் உள்ள சார்ந்தோரின் எண்ணிக்கையைத் தெரிவிக்கவும்.",
        "bn": "আপনার বাবার নাম, মায়ের নাম এবং পরিবারে নির্ভরশীল সদস্যের সংখ্যা জানান।",
        "mr": "कृपया आपल्या वडिलांचे नाव, आईचे नाव आणि कुटुंबातील अवलंबितांची संख्या सांगा।",
        "te": "దయచేసి మీ తండ్రి పేరు, తల్లి పేరు మరియు మీ ఇంట్లో ఆధారపడినవారి సంఖ్య చెప్పండి.",
    },
    "bank": {
        "en": "Please provide your bank name, account number, and the 11-character IFSC code.",
        "hi": "कृपया अपने बैंक का नाम, खाता संख्या और 11-अक्षरों का IFSC कोड प्रदान करें।",
        "ta": "உங்கள் வங்கி பெயர், கணக்கு எண் மற்றும் 11-எழுத்து IFSC குறியீட்டை வழங்கவும்.",
        "bn": "আপনার ব্যাংকের নাম, অ্যাকাউন্ট নম্বর এবং ১১-অক্ষরের আইএফএসসি কোড প্রদান করুন।",
        "mr": "कृपया आपल्या बँकेचे नाव, खाते क्रमांक आणि ११-अक्षरी IFSC कोड द्या।",
        "te": "దయచేసి మీ బ్యాంక్ పేరు, ఖాతా నంబర్ మరియు 11-అక్షరాల IFSC కోడ్ అందించండి.",
    },
}


def handle_explain_page(page_id: str, language: str):
    page_prompts = _PROMPTS.get(page_id, _PROMPTS["identity"])
    explanation  = page_prompts.get(language) or page_prompts["en"]
    return {"explanation": explanation}


def handle_get_schema():
    schema_path = os.path.join("schemas", "form_schema.json")
    try:
        with open(schema_path, "r") as f:
            return json.load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))