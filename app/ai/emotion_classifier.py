EMOTION_KEYWORDS = {
    "joy": [
        "happy", "happiness", "joy", "joyful", "great", "excellent", "amazing",
        "wonderful", "fantastic", "good", "love", "smile", "laugh", "fun",
        "excited", "elated", "cheerful", "delighted", "glad", "pleased",
        "blessed", "grateful", "content", "proud", "win", "success", "celebrate",
        "awesome", "brilliant", "thrilled", "enjoy", "positive", "calm", "promotion"
    ],
    "sadness": [
        "sad", "sadness", "unhappy", "depressed", "depression", "cry", "crying",
        "tears", "grief", "loss", "lonely", "alone", "hopeless", "miserable",
        "heartbroken", "disappointed", "melancholy", "sorrowful", "gloomy",
        "down", "low", "blue", "hurt", "pain", "suffer", "devastated", "despair",
        "miss", "regret", "fail", "failure", "terrible", "awful", "bad"
    ],
    "anger": [
        "angry", "anger", "mad", "furious", "rage", "hate", "frustrated",
        "annoyed", "irritated", "livid", "outraged", "resentful", "hostile",
        "bitter", "disgusted", "offended", "infuriated", "upset", "stress",
        "stressed", "overwhelmed", "conflict", "fight", "argument", "blame"
    ],
    "fear": [
        "afraid", "fear", "scared", "frightened", "terrified", "anxious",
        "anxiety", "worry", "worried", "nervous", "panic", "dread", "horror",
        "phobia", "insecure", "uncertain", "helpless", "vulnerable", "threat",
        "dangerous", "risk", "apprehensive", "uneasy", "tense", "shaking"
    ],
    "surprise": [
        "surprised", "surprise", "shocked", "astonished", "amazed", "wow",
        "unexpected", "suddenly", "incredible", "unbelievable", "stunned",
        "speechless", "disbelief", "jaw", "revelation", "discovered", "found out",
        "realized", "never knew", "didn't expect", "caught off guard"
    ]
}


def extract_emotion(text: str) -> dict:
    """Extract primary emotion from text using keyword scoring.
    Returns emotion name and score between 0.0 and 1.0.
    """
    if not text:
        return {"emotion": "joy", "score": 0.3}

    text_lower = text.lower()
    scores = {}
    for emotion, keywords in EMOTION_KEYWORDS.items():
        count = sum(1 for kw in keywords if kw in text_lower)
        scores[emotion] = count

    total = sum(scores.values())
    if total == 0:
        # Default neutral state — return joy with low score
        return {"emotion": "joy", "score": 0.3}

    dominant = max(scores, key=lambda e: scores[e])
    raw_score = scores[dominant]
    # Normalise: cap at 10 hits = 1.0
    normalized_score = min(1.0, 0.3 + (raw_score / 10) * 0.7)

    return {"emotion": dominant, "score": round(normalized_score, 3)}


def analyze_multi_emotion(text: str) -> dict:
    """Return all 5 emotion raw scores (0-1 each) for a given text.
    Used by the /emotions/today endpoint for detailed breakdown.
    """
    if not text:
        return {e: 0.0 for e in EMOTION_KEYWORDS}

    text_lower = text.lower()
    raw = {}
    for emotion, keywords in EMOTION_KEYWORDS.items():
        raw[emotion] = sum(1 for kw in keywords if kw in text_lower)

    total = sum(raw.values()) or 1
    percentages = {e: round((raw[e] / total) * 100, 1) for e in raw}
    return percentages

