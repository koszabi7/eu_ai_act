"""Localised server messages (the browser UI carries its own copy of the interface texts)."""

M = {
    "en": {
        "invalid_language": "Please choose English or Hungarian.",
        "too_short": "The description is too short (at least {min} characters).",
        "too_long": "The description is too long (at most {max} characters).",
        "empty": "The text is empty.",
        "bad_file_type": "Only .txt files are accepted.",
        "file_too_large": "The file is too large (at most 20 KB).",
        "too_many_words": "The file has too many words (at most 2,000).",
        "not_utf8": "The file is not valid UTF-8 text.",
        "bad_request": "The request could not be understood.",
        "body_too_large": "The request is too large.",
        "rate_limited": "Too many requests. Please try again in {wait} seconds.",
        "service_unavailable": "The AI service is temporarily unavailable. Please try again.",
        "internal": "Something went wrong on our side.",
        "not_found": "Provision not found.",
    },
    "hu": {
        "invalid_language": "Kérjük, válasszon angol vagy magyar nyelvet.",
        "too_short": "A leírás túl rövid (legalább {min} karakter).",
        "too_long": "A leírás túl hosszú (legfeljebb {max} karakter).",
        "empty": "A szöveg üres.",
        "bad_file_type": "Csak .txt fájl fogadható el.",
        "file_too_large": "A fájl túl nagy (legfeljebb 20 KB).",
        "too_many_words": "A fájlban túl sok a szó (legfeljebb 2000).",
        "not_utf8": "A fájl nem érvényes UTF-8 szöveg.",
        "bad_request": "A kérés nem értelmezhető.",
        "body_too_large": "A kérés túl nagy.",
        "rate_limited": "Túl sok kérés. Kérjük, próbálja újra {wait} másodperc múlva.",
        "service_unavailable": "Az MI-szolgáltatás átmenetileg nem érhető el. Kérjük, próbálja újra.",
        "internal": "Hiba történt a szerver oldalán.",
        "not_found": "A rendelkezés nem található.",
    },
}


def msg(lang: str, code: str, **kw) -> str:
    table = M.get(lang, M["en"])
    return table[code].format(**kw)
