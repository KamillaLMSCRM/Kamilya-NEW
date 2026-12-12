import re

_TOK = re.compile(r"\d+(?:[.,]\d+)?|[^\W\d_]+|>=|<=|!=|<>|[≥≤≠<>=—–/%+-]")
_WORD_NUMBERS = (
    r"(?<!\w)(?:ноль|один|одна|одно|два|две|три|четыре|пять|шесть|семь|восемь|девять|десять|"
    r"одиннадцать|двенадцать|тринадцать|четырнадцать|пятнадцать|шестнадцать|семнадцать|восемнадцать|"
    r"девятнадцать|двадцать|тридцать|сорок|пятьдесят|шестьдесят|семьдесят|восемьдесят|девяносто|"
    r"сто|двести|триста|четыреста|пятьсот|шестьсот|семьсот|восемьсот|девятьсот|"
    r"нөл|бір|екі|үш|төрт|бес|алты|жеті|сегіз|тоғыз|он|жиырма|отыз|қырық|елу|алпыс|жетпіс|сексен|тоқсан|жүз)(?!\w)"
)
_PATS: dict[str, re.Pattern[str]] = {
    "numbers": re.compile(r"\d+(?:[.,]\d+)?|>=|<=|!=|<>|[<>≥≤≠=+−-]|" + _WORD_NUMBERS, re.I),
    "units": re.compile(
        r"%|(?<![\w])(?:процент\w*|пайыз\w*|кг|kg|тонн\w*|литр\w*|метр\w*|"
        r"дн\w*|день|дня|дней|күн\w*|апта\w*|недел\w*|час\w*|сағат\w*|месяц\w*|ай(?:да|дан|ға|лар)?|год\w*|лет|жыл\w*)(?![\w])",
        re.I,
    ),
    "temporal": re.compile(
        r"(?<![\w])(?:не менее|не более|кемінде|аспайды|до|после|через|в течение|не позднее|не ранее|бұрын|кейін|дейін|ішінде|"
        r"before|after|within|until|since|\d{1,2}[./]\d{1,2}(?:[./]\d{2,4})?)(?![\w])",
        re.I,
    ),
    "negation": re.compile(
        r"(?<![\w])(?:не|нет|никогда|без|емес|жоқ|ешқашан|not|no|never|without)(?![\w])",
        re.I,
    ),
    "exception": re.compile(
        r"(?<![\w])(?:если не|кроме|за исключением|болмаса|басқа|unless|except|excluding)(?![\w])",
        re.I,
    ),
    "condition": re.compile(
        r"(?<![\w])(?:если|при|при условии|только если|в случае|егер|болған жағдайда|"
        r"if|when|provided|in case)(?![\w])",
        re.I,
    ),
    "actor": re.compile(
        r"(?<![\w])(?:кладовщик\w*|оператор\w*|инспектор\w*|аудитор\w*|менеджер\w*|"
        r"поставщик\w*|кассир\w*|директор\w*|сотрудник\w*|за[её]мщик\w*|начальник\w*|"
        r"қоймашы\w*|қызметкер\w*|басшы\w*|жеткізуші\w*|водитель\w*|жүргізуші\w*)(?![\w])",
        re.I,
    ),
    "action": re.compile(
        r"(?<![\w])(?:проверяет|сверяет|хранит|хранить|проверить|оформляет|переда[её]т|принимает|отгружает|"
        r"тексер\w*|сақтайды|сақтау|қабылдайды|жөнелтеді|"
        r"check\w*|verif\w*|stor\w*|receiv\w*|transfer\w*|approv\w*)(?![\w])",
        re.I,
    ),
    "modality": re.compile(
        r"(?<![\w])(?:должен\w*|обязан\w*|может|можно|запрещено|требуется|"
        r"міндетті|керек|қажет|мүмкін|must|shall|may|required|mandatory)(?![\w])",
        re.I,
    ),
}

def tokens(text: str) -> tuple[str, ...]:
    return tuple(_TOK.findall(text.casefold()))


def literal(text: str) -> str:
    return " ".join(text.casefold().split()).removesuffix(".").rstrip()


def signals(text: str) -> dict[str, tuple[str, ...]]:
    return {k: tuple(m[0].casefold() for m in pattern.finditer(text)) for k, pattern in _PATS.items()}


_STOP = frozenset("если когда только случае кроме дейін кейін бұрын егер және үшін ішінде қажет "
                  "должен должна необходимо менее более после течение каждый нужно через".split())


def anchors(text: str) -> frozenset[str]:
    return frozenset(w for w in tokens(text) if len(w) >= 3 and w.isalpha()
                     and w not in _STOP and not _PATS["units"].fullmatch(w) and not _PATS["numbers"].fullmatch(w))


def locations(text: str, offset: int) -> dict[str, list[tuple[int, int]]]:
    """Coordinates only. Never copy customer text into the registry."""
    spans: dict[str, list[tuple[int, int]]] = {}
    for key, pattern in _PATS.items():
        matches = [(offset + m.start(), offset + m.end()) for m in pattern.finditer(text)]
        if matches:
            spans[key] = matches
    return spans
