#!/usr/bin/env python3
"""Read a sex from a Portuguese or Spanish spelling.

Brazil and Argentina do not publish a sex column. This is not that column.
Maria or Ana as the first name is a girl. Jose, Juan, or Joao as the first
name is a boy. A name ending in A is a girl, and one ending in O is a boy,
apart from a short list the other way. A name ending in AS, OS, US, or IAS
is a boy. A name ending in Y is a girl unless it is on the boys' list.
A consonant ending is a boy unless the spelling is on the girls' list.
A name ending in U is a boy unless it is on the girls' list.
NOMBRE UNICO is not a name and stays out of both sexes.
"""

from __future__ import annotations

import unicodedata

GIRL_FIRST = {"MARIA", "ANA", "ANNA"}
BOY_FIRST = {
    "JOSE", "JUAN", "PEDRO", "LUIS", "CARLOS", "MIGUEL", "ANGEL",
    "FRANCISCO", "SANTIAGO", "JESUS", "JOAO", "JOAQUIM",
}

# Ending A, but a boy's name. Luca and Bautista are the ones that matter.
MALE_A = {
    "BAUTISTA", "LUCA", "LUCCA", "LUKA", "GIANLUCA", "GIANLUCCA",
    "JOSHUA", "EZRA", "BORJA", "MUSTAFA", "MUSA", "NIKITA", "BLAS",
}
# Ending O, but a girl's name.
FEMALE_O = {
    "ROCIO", "ROSARIO", "CONSUELO", "AMPARO", "SOCORRO", "CIELO",
    "LORETO", "MILAGRO", "LUCERO",
}
# Ending Y or I, but a boy's name.
MALE_Y = {
    "ANTHONY", "ANTONY", "HENRY", "JEREMY", "TONY", "ROY", "JOEY",
    "TOMMY", "JIMMY", "RICKY", "JOHNNY", "HARRY", "LARRY", "GARY",
    "BARRY", "TERRY", "CASEY", "RILEY", "ELOY", "KENAY",
}
MALE_I = {
    "DAVI", "RAVI", "LEVI", "ELI", "ALEXI", "DIMITRI", "GEOVANNI",
    "GIOVANNI", "GIOVANNY", "INAKI", "INTI", "ISAI", "KENAI",
}

# A consonant or E ending that is still a girl's name, plus a few decisions
# for spellings the ending rule would split the other way. Cruz is read as
# a girl. Noah, Denis, Jael, and Michel are read as boys.
GIRLS = {
    "LUZ", "PAZ", "MAR", "FLOR", "SOL", "BELEN", "CARMEN", "PILAR",
    "MERCEDES", "ANGELES", "DOLORES", "SOLEDAD", "TRINIDAD", "GUADALUPE",
    "ABIGAIL", "ZOE", "AMBAR", "AYLEN", "EMILY", "MAITE", "ELIZABETH",
    "ELIZABET", "MAILEN", "AYLIN", "CELESTE", "ISABEL", "NOEMI", "CHLOE",
    "MONSERRAT", "ASHLEY", "DENISSE", "MAYTE", "ALICE", "LEONOR", "MATILDE",
    "MONTSERRAT", "DOMINIQUE", "AMY", "EIMY", "LISBETH", "JULIETTE",
    "SCARLETT", "LESLIE", "ALINE", "ELAINE", "KHLOE", "ZEYNEP", "ARIADNE",
    "ISIS", "LIZ", "JADE", "MAVIE", "BEATRIZ", "ELUNEY", "LUJAN", "FELICITAS",
    "QUIMEY", "KIMEY", "NAIR", "ALAI", "MAITEN", "IRUPE", "ALELI", "EMILCE",
    "ITATI", "DAMARIS", "INES", "LOURDES", "RAQUEL", "RUTH", "ESTHER",
    "IRENE", "CAROL", "CAROLINE", "NICOLE", "MICHELLE", "MABEL", "GENESIS",
    "MIRIAM", "JUDITH", "NAOMI", "SALOME", "PENELOPE", "ESME", "ROSE", "MARY",
    "SARAH", "KAREN", "ELLEN", "HELEN", "BETH", "INGRID", "ASTRID", "MARGOT",
    "CLAIRE", "JANE", "JANET", "JENNIFER", "STEPHANIE", "VALERIE", "VIVIAN",
    "WENDY", "SHARON", "SUSAN", "JOYCE", "KAY", "MAY", "APRIL", "JUNE", "ABRIL",
    "MILAGROS", "NIEVES", "ARACELI", "CANDELARIA", "CRUZ", "NAHIR", "ALAY",
    "ADALIS", "ADELE", "AILEEN", "AILEN", "AILIN", "AILYN", "AIME", "AIMEE",
    "ALANIS", "ALIS", "ALISON", "ALISSON", "ALLISON", "ALYSON", "AMARIS",
    "AMBER", "AMELIE", "ANABEL", "ANAIS", "ANGIE", "ARELIS", "ARELYS", "ARLET",
    "ARLETH", "AVRIL", "AYELEN", "AYME", "AYSEL", "AZUL", "BERENICE", "BETSABE",
    "BRIGITTE", "CHANTAL", "CHARLOTTE", "CLARIBEL", "CLOE", "CORAL", "CRISTAL",
    "CRISTEL", "DAENERYS", "DAFNE", "DANAE", "DAYLIN", "DENISE", "DESIRE",
    "DESIREE", "DULCE", "EDITH", "EILEEN", "ELEONOR", "ELIF", "ELISABET",
    "ELISABETH", "ESTER", "EUNICE", "EVELIN", "EVELYN", "GISEL", "GLADYS",
    "HANNAH", "HAYDEE", "HELLEN", "IRIS", "ITZEL", "IVON", "IVONNE", "JANETH",
    "JAQUELIN", "JASMIN", "JAZLYN", "JAZMIN", "JENIFER", "JESIAH", "JEZABEL",
    "JOCELYN", "JOSELIN", "JOSELYN", "JOSSELYN", "JULIETH", "KATERIN", "KEREN",
    "LEAH", "LEIRE", "LILIAN", "LIS", "LISBET", "LISET", "LISETH", "LISSET",
    "LIZBETH", "LIZETH", "LUPE", "MADDISON", "MADELEIN", "MADELYN", "MADISON",
    "MADISSON", "MAGGIE", "MAILIN", "MAILYN", "MAITHE", "MARIAM", "MARIAN",
    "MARIBEL", "MARIE", "MARIEL", "MARILIN", "MARILU", "MARILYN", "MARISOL",
    "MARLEN", "MAYLEN", "MAYLIN", "MEGAN", "MEGHAN", "MELANIE", "MELEK",
    "MEREDITH", "MICAL", "MIRIAN", "MISHEL", "MONSERRATH", "MURIEL", "NATALIE",
    "NATIVIDAD", "NICOL", "NICOLLE", "RUT", "SHANTAL", "SHERAZADE", "SHERLYN",
    "SOLANGE", "SOPHIE", "SELENE", "CELENE", "MARLENE", "DARLENE", "MILENE",
    "ARLENE", "ADILENE", "SILENE", "LIAH", "TAHIS", "TAIS", "TAMAR", "THAIS",
    "YAILIN", "YAMILE",
    "YAMILET", "YAMILETH", "YANET", "YANETH", "YASMIN", "YAZMIN", "YENIFER",
    "YERALDIN", "YOSELIN", "YOSELYN", "YUDITH", "ZHOE",
}
BOYS = {
    "NOAH", "DENIS", "JAEL", "MICHEL", "ALI", "SANTOS", "DARIAN", "YAEL",
    "YADIEL", "NAZARENO", "AMARU", "ANDY", "ANTU", "JOAN", "RENE", "YESHUA",
}
# Ending U, but a girl's name. Malu and Calu are short forms. Aranzazu,
# Cansu, Oyku, and Arzu are girls' names that do not end in A.
GIRL_U = {
    "MALU", "CALU", "ARANZAZU", "ARANTZAZU", "CANSU", "OYKU", "NALU", "LULU",
    "ANALU", "SARAYU", "FATOU", "ARZU", "AZU", "LILU", "MILU", "NURBANU",
    "LILOU", "YUNSU", "EMMYLOU", "KANSU", "CANZU", "SARILU", "ASTOU", "AYLU",
}


def fold(name: str) -> str:
    text = name.strip().upper()
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return text.replace("Œ", "OE").replace("Æ", "AE")


def _token(folded: str, first: bool) -> str:
    parts = [part for part in folded.replace("-", " ").split() if part]
    if not parts:
        return folded
    return parts[0] if first else parts[-1]


def sex_of(name: str) -> str | None:
    """Return ``g``, ``b``, or None when the spelling is not a name."""
    folded = fold(name)
    if not folded or folded == "NOMBRE UNICO":
        return None
    if folded in BOYS:
        return "b"
    if folded in GIRLS:
        return "g"
    first = _token(folded, True)
    last = _token(folded, False)
    if first in GIRL_FIRST:
        return "g"
    if first in BOY_FIRST:
        return "b"
    if last in BOYS:
        return "b"
    if last in GIRLS or last in FEMALE_O:
        return "g"
    if last in MALE_A or last in MALE_Y or last in MALE_I:
        return "b"
    if last.endswith(("IAS", "AS", "OS", "US")):
        return "b"
    if last.endswith("A"):
        return "g"
    if last.endswith("O"):
        return "b"
    if last.endswith("Y"):
        return "g"
    if last.endswith(("ETTE", "ELLE", "INE", "ISSE", "ESSE")):
        return "g"
    if last.endswith("I"):
        return "g"
    if last.endswith("U"):
        return "g" if last in GIRL_U else "b"
    if last and last[-1] in "BCDFGHJKLMNPQRSTVWXZ":
        return "b"
    if last.endswith("E"):
        return "b"
    return None
