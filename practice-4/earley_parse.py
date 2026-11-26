def earley_parse(tokens, grammar, start="S"):
    """
    tokens: список терминалов.
    grammar: dict[str, list[list[str]]] — правила; пустой список [] означает epsilon.
    start: начальный нетерминал.
    Возвращает True/False (допуск).
    """
    augmented_start = "__START__"
    grammar = dict(grammar)
    grammar[augmented_start] = [[start]]

    chart = [set() for _ in range(len(tokens) + 1)]
    chart[0].add((augmented_start, (start,), 0, 0))

    for j in range(len(tokens) + 1):
        changed = True
        while changed:
            changed = False
            for state in list(chart[j]):
                lhs, rhs, dot, origin = state

                # Завершение (completion)
                if dot == len(rhs):
                    for (lhs2, rhs2, dot2, origin2) in list(chart[origin]):
                        if dot2 < len(rhs2) and rhs2[dot2] == lhs:
                            new = (lhs2, rhs2, dot2 + 1, origin2)
                            if new not in chart[j]:
                                chart[j].add(new)
                                changed = True

                # Сканирование (scanning):
                elif rhs[dot] not in grammar:
                    if j < len(tokens) and rhs[dot] == tokens[j]:
                        new = (lhs, rhs, dot + 1, origin)
                        if new not in chart[j + 1]:
                            chart[j + 1].add(new)

                # Предсказание (prediction):
                else:
                    nt = rhs[dot]
                    for prod in grammar.get(nt, []):
                        new = (nt, tuple(prod), 0, j)
                        if new not in chart[j]:
                            chart[j].add(new)
                            changed = True

    return any(
        lhs == augmented_start and dot == len(rhs) and origin == 0
        for (lhs, rhs, dot, origin) in chart[len(tokens)]
    )


DEMO_GRAMMAR = {
    "S": [["A", "B"]],
    "A": [["a"], ["A", "A"]],
    "B": [["b"], ["B", "B"]],
}

if __name__ == "__main__":
    tests = [
        ["a", "a", "b", "b", "b", "b"],
        ["a", "a", "a"],
        ["a", "a", "a", "b", "b", "a"],
        list("aaaaaabbbbbb"),
    ]
    for tokens in tests:
        got = earley_parse(tokens, DEMO_GRAMMAR)
        print(tokens, "->", got)