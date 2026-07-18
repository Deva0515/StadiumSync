"""
Offline translation strings for StadiumGPT AI's rule-based chat fallback.

These let the multilingual assistant demo work end-to-end without a Gemini
API key. When a key is configured, Gemini handles translation directly and
this module isn't used for chat replies.
"""

from typing import Dict

LANGUAGE_CODE: Dict[str, str] = {
    "English": "en",
    "Spanish": "es",
    "French": "fr",
    "Arabic": "ar",
    "Hindi": "hi",
}

# Sentence templates per intent, keyed by language code, with {placeholders}
# filled in from live stadium_data.json values.
REPLY_TEMPLATES: Dict[str, Dict[str, str]] = {
    "en": {
        "gate_info": "{gate} is at the {location}. Current crowd level: {crowd}. Estimated wait: {wait} minutes.",
        "restroom": "Nearest restroom: {name} - currently {status}.",
        "emergency": "Emergency exits: {names}. Both are currently clear - follow staff signage.",
        "medical": "{name} is {status}. Look for the red-cross signage near the concourse.",
        "parking": "Parking is {percent}% full with {spots} spots available.",
        "metro": "Metro is {status}, next train in {mins} minutes.",
        "bus": "Bus service is {status}, next bus in {mins} minutes.",
        "quietest": "{gate} currently has the lowest crowd - only {wait} min wait.",
        "translate_hint": "Set a GEMINI_API_KEY for live AI translation of any phrase. Example: 'Welcome' -> '{welcome}'.",
        "seat": "Check your ticket for section, row and seat number, then follow the numbered concourse signs from your entry gate.",
        "default": "I can help with gates, restrooms, medical, emergency exits, parking, transportation, crowd levels, seating and translations. Try asking 'Where is Gate B?' or 'Find nearest restroom.'",
    },
    "es": {
        "gate_info": "{gate} está en la {location}. Nivel de afluencia actual: {crowd}. Espera estimada: {wait} minutos.",
        "restroom": "Baño más cercano: {name} - actualmente {status}.",
        "emergency": "Salidas de emergencia: {names}. Ambas están despejadas - siga las señales del personal.",
        "medical": "{name} está {status}. Busque la señal de cruz roja cerca del pasillo.",
        "parking": "El estacionamiento está {percent}% lleno con {spots} espacios disponibles.",
        "metro": "El metro está {status}, próximo tren en {mins} minutos.",
        "bus": "El servicio de autobús está {status}, próximo autobús en {mins} minutos.",
        "quietest": "{gate} tiene actualmente la menor afluencia - solo {wait} min de espera.",
        "translate_hint": "Configure una GEMINI_API_KEY para traducción con IA en vivo. Ejemplo: 'Welcome' -> '{welcome}'.",
        "seat": "Revise su boleto para conocer la sección, fila y número de asiento, luego siga las señales numeradas del pasillo desde su puerta de entrada.",
        "default": "Puedo ayudarte con puertas, baños, servicios médicos, salidas de emergencia, estacionamiento, transporte, niveles de afluencia, asientos y traducciones. Prueba preguntando '¿Dónde está la Puerta B?' o 'Encuentra el baño más cercano.'",
    },
    "fr": {
        "gate_info": "{gate} se trouve à {location}. Niveau d'affluence actuel : {crowd}. Attente estimée : {wait} minutes.",
        "restroom": "Toilettes les plus proches : {name} - actuellement {status}.",
        "emergency": "Sorties de secours : {names}. Les deux sont actuellement dégagées - suivez la signalisation du personnel.",
        "medical": "{name} est {status}. Cherchez le panneau croix rouge près de l'esplanade.",
        "parking": "Le parking est plein à {percent} % avec {spots} places disponibles.",
        "metro": "Le métro est {status}, prochain train dans {mins} minutes.",
        "bus": "Le service de bus est {status}, prochain bus dans {mins} minutes.",
        "quietest": "{gate} a actuellement le moins d'affluence - seulement {wait} min d'attente.",
        "translate_hint": "Configurez une GEMINI_API_KEY pour la traduction IA en direct. Exemple : 'Welcome' -> '{welcome}'.",
        "seat": "Vérifiez votre billet pour la section, la rangée et le numéro de siège, puis suivez les panneaux numérotés depuis votre porte d'entrée.",
        "default": "Je peux vous aider avec les portes, les toilettes, les services médicaux, les sorties de secours, le parking, les transports, les niveaux d'affluence, les sièges et les traductions. Essayez de demander « Où est la Porte B ? » ou « Trouver les toilettes les plus proches ».",
    },
    "ar": {
        "gate_info": "{gate} يقع عند {location}. مستوى الازدحام الحالي: {crowd}. وقت الانتظار المقدر: {wait} دقيقة.",
        "restroom": "أقرب دورة مياه: {name} - الحالة حالياً {status}.",
        "emergency": "مخارج الطوارئ: {names}. كلاهما سالك حالياً - يرجى اتباع إرشادات الموظفين.",
        "medical": "{name} حالته {status}. ابحث عن لافتة الصليب الأحمر بالقرب من الممر.",
        "parking": "موقف السيارات ممتلئ بنسبة {percent}% مع توفر {spots} مكانًا.",
        "metro": "المترو {status}، القطار التالي خلال {mins} دقيقة.",
        "bus": "خدمة الحافلات {status}، الحافلة التالية خلال {mins} دقيقة.",
        "quietest": "{gate} لديه حالياً أقل ازدحام - فقط {wait} دقيقة انتظار.",
        "translate_hint": "قم بتعيين GEMINI_API_KEY للترجمة الفورية بالذكاء الاصطناعي. مثال: 'Welcome' -> '{welcome}'.",
        "seat": "تحقق من تذكرتك لمعرفة القسم والصف ورقم المقعد، ثم اتبع اللافتات المرقمة من بوابة الدخول الخاصة بك.",
        "default": "يمكنني مساعدتك بخصوص البوابات، دورات المياه، الخدمات الطبية، مخارج الطوارئ، مواقف السيارات، المواصلات، مستويات الازدحام، المقاعد والترجمة. جرّب أن تسأل 'أين البوابة B؟' أو 'أقرب دورة مياه'.",
    },
    "hi": {
        "gate_info": "{gate} {location} पर स्थित है। वर्तमान भीड़ स्तर: {crowd}। अनुमानित प्रतीक्षा समय: {wait} मिनट।",
        "restroom": "निकटतम शौचालय: {name} - वर्तमान स्थिति {status}।",
        "emergency": "आपातकालीन निकास: {names}। दोनों वर्तमान में स्पष्ट हैं - कृपया स्टाफ के संकेतों का पालन करें।",
        "medical": "{name} {status} है। कृपया कॉनकोर्स के पास रेड-क्रॉस संकेत देखें।",
        "parking": "पार्किंग {percent}% भरी है, {spots} स्थान उपलब्ध हैं।",
        "metro": "मेट्रो {status} है, अगली ट्रेन {mins} मिनट में।",
        "bus": "बस सेवा {status} है, अगली बस {mins} मिनट में।",
        "quietest": "{gate} में वर्तमान में सबसे कम भीड़ है - केवल {wait} मिनट की प्रतीक्षा।",
        "translate_hint": "लाइव एआई अनुवाद के लिए GEMINI_API_KEY सेट करें। उदाहरण: 'Welcome' -> '{welcome}'।",
        "seat": "अपने टिकट पर सेक्शन, रो और सीट नंबर देखें, फिर अपने प्रवेश द्वार से क्रमांकित कॉनकोर्स संकेतों का पालन करें।",
        "default": "मैं गेट, शौचालय, चिकित्सा, आपातकालीन निकास, पार्किंग, परिवहन, भीड़ स्तर, सीटिंग और अनुवाद में मदद कर सकता हूं। कोशिश करें 'गेट B कहाँ है?' या 'निकटतम शौचालय खोजें।'",
    },
}

# Fixed-vocabulary translations for values pulled straight out of stadium_data.json.
LOCATION_TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "North Entrance": {"es": "Entrada Norte", "fr": "Entrée Nord", "ar": "المدخل الشمالي", "hi": "उत्तर प्रवेश द्वार"},
    "East Entrance": {"es": "Entrada Este", "fr": "Entrée Est", "ar": "المدخل الشرقي", "hi": "पूर्व प्रवेश द्वार"},
    "South Entrance": {"es": "Entrada Sur", "fr": "Entrée Sud", "ar": "المدخل الجنوبي", "hi": "दक्षिण प्रवेश द्वार"},
    "West Entrance": {"es": "Entrada Oeste", "fr": "Entrée Ouest", "ar": "المدخل الغربي", "hi": "पश्चिम प्रवेश द्वार"},
}

FACILITY_NAME_TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "Restroom - Level 1": {"es": "Baño - Nivel 1", "fr": "Toilettes - Niveau 1", "ar": "دورة مياه - الطابق 1", "hi": "शौचालय - स्तर 1"},
    "Restroom - Level 2": {"es": "Baño - Nivel 2", "fr": "Toilettes - Niveau 2", "ar": "دورة مياه - الطابق 2", "hi": "शौचालय - स्तर 2"},
    "Medical Center": {"es": "Centro Médico", "fr": "Centre Médical", "ar": "المركز الطبي", "hi": "चिकित्सा केंद्र"},
    "Emergency Exit 1": {"es": "Salida de Emergencia 1", "fr": "Sortie de Secours 1", "ar": "مخرج الطوارئ 1", "hi": "आपातकालीन निकास 1"},
    "Emergency Exit 2": {"es": "Salida de Emergencia 2", "fr": "Sortie de Secours 2", "ar": "مخرج الطوارئ 2", "hi": "आपातकालीन निकास 2"},
}

STATUS_TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "Available": {"es": "Disponible", "fr": "Disponible", "ar": "متاح", "hi": "उपलब्ध"},
    "Busy": {"es": "Ocupado", "fr": "Occupé", "ar": "مزدحم", "hi": "व्यस्त"},
    "Clear": {"es": "Despejado", "fr": "Dégagé", "ar": "سالك", "hi": "स्पष्ट"},
    "Running": {"es": "En funcionamiento", "fr": "En service", "ar": "يعمل", "hi": "चालू"},
    "Open": {"es": "Abierto", "fr": "Ouvert", "ar": "مفتوح", "hi": "खुला"},
}

CROWD_TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "High": {"es": "Alto", "fr": "Élevé", "ar": "مرتفع", "hi": "अधिक"},
    "Medium": {"es": "Medio", "fr": "Moyen", "ar": "متوسط", "hi": "मध्यम"},
    "Low": {"es": "Bajo", "fr": "Faible", "ar": "منخفض", "hi": "कम"},
}

JOIN_WORD: Dict[str, str] = {"en": "and", "es": "y", "fr": "et", "ar": "و", "hi": "और"}

WELCOME_TRANSLATIONS: Dict[str, str] = {
    "en": "Welcome", "es": "Bienvenido", "fr": "Bienvenue", "ar": "أهلاً وسهلاً", "hi": "स्वागत है"
}


def translate_value(value: str, lang_code: str, table: Dict[str, Dict[str, str]]) -> str:
    """Look up `value` in a fixed-vocabulary translation table, English by default."""
    if lang_code == "en":
        return value
    return table.get(value, {}).get(lang_code, value)
