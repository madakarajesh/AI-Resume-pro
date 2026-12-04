import re

def extract_keywords(text):

    words = re.findall(
        r'\b[A-Za-z][A-Za-z+#.]{2,25}\b',
        text.lower()
    )

    stop_words = {
        "the", "and", "for", "with", "are", "you",
        "your", "this", "that", "from", "have",
        "has", "will", "our", "job", "role",
        "looking", "candidate", "required",
        "years", "year", "experience"
    }

    keywords = []

    for word in words:

        if word not in stop_words:
            keywords.append(word)

    return list(set(keywords))