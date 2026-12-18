from deep_translator import GoogleTranslator


def id_ke_en(teks: str) -> str:
    """Terjemahkan teks Indonesia ke Inggris."""
    return GoogleTranslator(source="id", target="en").translate(teks)
  
