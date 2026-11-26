class Token:
    def __init__(self, type, value, line, col):
        self.type = type
        self.value = value
        self.line = line
        self.col = col
    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, {self.line}:{self.col})"

class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.line = 1
        self.col = 1
        self.tokens = []
        self.errors = []
        self.current_char = self.text[self.pos] if self.text else None

    def advance(self):
        if self.current_char == '\n':
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        self.pos += 1
        if self.pos < len(self.text):
            self.current_char = self.text[self.pos]
        else:
            self.current_char = None

    def peek(self):
        if self.pos + 1 < len(self.text):
            return self.text[self.pos + 1]
        return None

    def tokenize(self):
        while self.current_char is not None:
            if self.current_char.isspace():
                self.advance()
            elif self.current_char.isdigit():
                self.tokenize_number()
            elif self.current_char.isalpha():
                self.tokenize_var()
            elif self.current_char in '+-*/=()':
                self.tokens.append(Token('OP', self.current_char, self.line, self.col))
                self.advance()
            elif self.current_char == ';':
                self.tokens.append(Token('SEMI', ';', self.line, self.col))
                self.advance()
            else:
                self.errors.append(
                    f"Лексическая ошибка: строка {self.line}, колонка {self.col}: "
                    f"недопустимый символ '{self.current_char}'"
                )
                self.advance()
        self.tokens.append(Token('EOF', '', self.line, self.col))

    def tokenize_number(self):
        start_line, start_col = self.line, self.col
        num_str = ''
        while self.current_char is not None and self.current_char.isdigit():
            num_str += self.current_char
            self.advance()
        if self.current_char == '.':
            num_str += '.'
            self.advance()
            if self.current_char is None or not self.current_char.isdigit():
                self.errors.append(
                    f"Лексическая ошибка: строка {start_line}, колонка {start_col}: "
                    f"вещественная константа должна содержать цифры после точки"
                )
                self.tokens.append(Token('NUM', num_str, start_line, start_col))
                return
            while self.current_char is not None and self.current_char.isdigit():
                num_str += self.current_char
                self.advance()
        self.tokens.append(Token('NUM', num_str, start_line, start_col))

    def tokenize_var(self):
        start_line, start_col = self.line, self.col
        var_str = ''
        while self.current_char is not None and self.current_char.isalpha():
            var_str += self.current_char
            self.advance()
        if len(var_str) > 2:
            self.errors.append(
                f"Лексическая ошибка: строка {start_line}, колонка {start_col}: "
                f"имя переменной '{var_str}' длиннее 2 символов"
            )
        self.tokens.append(Token('VAR', var_str, start_line, start_col))

class ParseError(Exception):
    pass

class Parser:
    def __init__(self, tokens, lexer_errors):
        self.tokens = tokens
        self.index = 0
        self.errors = list(lexer_errors)
        self.current_token = self.tokens[0] if self.tokens else None

    def peek(self):
        return self.tokens[self.index] if self.index < len(self.tokens) else None

    def peek_next(self):
        if self.index + 1 < len(self.tokens):
            return self.tokens[self.index + 1]
        return None

    def advance(self):
        token = self.peek()
        if token.type != 'EOF':
            self.index += 1
        return token

    def error(self, msg, token=None):
        if token is None:
            token = self.peek()
        self.errors.append(
            f"Синтаксическая ошибка: строка {token.line}, колонка {token.col}: {msg}"
        )

    def recover_to_semicolon_or_eof(self):
        while self.peek() and self.peek().type not in ('SEMI', 'EOF'):
            self.advance()

    def parse(self):
        self.parse_seq()
        return len(self.errors) == 0

    def parse_seq(self):
        while self.peek() and self.peek().type != 'EOF':
            try:
                self.parse_expr()
                if self.peek() and self.peek().type == 'SEMI':
                    self.advance()
                elif self.peek() and self.peek().type == 'EOF':
                    break
                else:
                    token = self.peek()
                    self.error(f"ожидался ';' или конец ввода, получено '{token.value}'", token)
                    raise ParseError()
            except ParseError:
                self.recover_to_semicolon_or_eof()
                if self.peek() and self.peek().type == 'SEMI':
                    self.advance()

    def parse_expr(self):
        if (self.peek() and self.peek().type == 'VAR' and
            self.peek_next() and self.peek_next().type == 'OP' and self.peek_next().value == '='):
            self.advance()  # VAR
            self.advance()  # '='
            self.parse_expr()  # правоассоциативное присваивание
        else:
            self.parse_add_expr()

    def parse_add_expr(self):
        self.parse_mul_expr()
        self.parse_add_tail()

    def parse_add_tail(self):
        while self.peek() and self.peek().type == 'OP' and self.peek().value in '+-':
            self.advance()
            self.parse_mul_expr()

    def parse_mul_expr(self):
        self.parse_unary()
        self.parse_mul_tail()

    def parse_mul_tail(self):
        while self.peek() and self.peek().type == 'OP' and self.peek().value in '*/':
            self.advance()
            self.parse_unary()

    def parse_unary(self):
        if self.peek() and self.peek().type == 'OP' and self.peek().value == '-':
            self.advance()
            self.parse_unary()
        else:
            self.parse_primary()

    def parse_primary(self):
        token = self.peek()
        if not token:
            self.error("неожиданный конец ввода")
            raise ParseError()
        if token.type == 'NUM':
            self.advance()
        elif token.type == 'VAR':
            self.advance()
        elif token.type == 'OP' and token.value == '(':
            self.advance()
            self.parse_expr()
            if self.peek() and self.peek().type == 'OP' and self.peek().value == ')':
                self.advance()
            else:
                self.error(
                    f"ожидалась ')', получено '{self.peek().value if self.peek() else 'EOF'}'"
                )
                raise ParseError()
        else:
            self.error(f"неожиданный токен '{token.value}' в выражении", token)
            raise ParseError()


def check_string(s):
    lexer = Lexer(s)
    lexer.tokenize()
    parser = Parser(lexer.tokens, lexer.errors)
    ok = parser.parse()
    return ok, parser.errors


def main():
    print("Введите выражения (разделитель ';'). Пустая строка — выход.")
    while True:
        try:
            line = input("> ")
        except EOFError:
            break
        if not line.strip():
            break
        ok, errors = check_string(line)
        if ok:
            print("Accepted")
        else:
            print("Rejected")
            for err in errors:
                print(err)


if __name__ == '__main__':
    main()