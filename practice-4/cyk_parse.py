def cyk_parse(tokens, grammar, start="S"):
    """
    tokens: список терминальных символов (например, ['a','b'])
    grammar: dict[str, list[str]]
        ключ — нетерминал, значение — список правых частей.
        Каждая правая часть: либо два нетерминала ("AB"), либо один терминал ("a").
    start: начальный нетерминал.
    Возвращает True, если цепочка допускается, иначе False.
    """
    n = len(tokens)
    if n == 0:
        return False

    table = [[set() for _ in range(n)] for _ in range(n)]

    terminal_rules = {}
    binary_rules = {}

    for lhs, rhs_list in grammar.items():
        for rhs in rhs_list:
            if len(rhs) == 1:
                terminal_rules.setdefault(rhs, set()).add(lhs)
            elif len(rhs) == 2:
                b, c = rhs[0], rhs[1]
                binary_rules.setdefault((b, c), set()).add(lhs)
            else:
                raise ValueError(f"Правило {lhs} -> {rhs} не соответствует НФХ")

    for i, tok in enumerate(tokens):
        table[i][i] = set(terminal_rules.get(tok, set()))

    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            cell = set()
            for k in range(i, j):
                left = table[i][k]
                right = table[k + 1][j]
                for b in left:
                    for c in right:
                        cell |= binary_rules.get((b, c), set())
            table[i][j] = cell

    return start in table[0][n - 1]

DEMO_GRAMMAR = {
    "S": ["AB"],
    "A": ["AA", "a"],
    "B": ["BB", "b"],
}

if __name__ == "__main__":
    tests = [
        ["a", "a", "b", "b", "b", "b"],
        ["a", "a", "a"],
        ["a", "a", "a", "b", "b", "a"],
        "aaaaaabbbbbb"
    ]
    for tokens in tests:
        got = cyk_parse(tokens, DEMO_GRAMMAR)
        print(tokens, "->", got)
