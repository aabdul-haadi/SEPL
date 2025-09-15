
#!/usr/bin/env python3
"""
Simplified English Programming Language Compiler
A concise interpreter for English-like programming code with boolean, otherwise, and is support.
"""

import re
from enum import Enum
from dataclasses import dataclass
from typing import List, Dict, Any, Union


class TokenType(Enum):
    # Literals
    NUMBER = "NUMBER"
    STRING = "STRING"
    BOOLEAN = "BOOLEAN"
    IDENTIFIER = "IDENTIFIER"
    # Keywords
    CREATE = "CREATE"
    SET = "SET"
    TO = "TO"
    DISPLAY = "DISPLAY"
    ADD = "ADD"
    SUBTRACT = "SUBTRACT"
    IF = "IF"
    THEN = "THEN"
    ELSE = "ELSE"
    REPEAT = "REPEAT"
    TIMES = "TIMES"
    IS = "IS"  # Added for optional 'is' in conditions
    # Operators
    EQUALS = "EQUALS"
    GREATER = "GREATER"
    LESS = "LESS"
    THAN = "THAN"
    # Symbols
    NEWLINE = "NEWLINE"
    EOF = "EOF"


@dataclass
class Token:
    type: TokenType
    value: str
    line: int = 1


class Lexer:
    KEYWORDS = {
        'create': TokenType.CREATE,
        'set': TokenType.SET,
        'to': TokenType.TO,
        'display': TokenType.DISPLAY,
        'show': TokenType.DISPLAY,
        'print': TokenType.DISPLAY,
        'add': TokenType.ADD,
        'subtract': TokenType.SUBTRACT,
        'if': TokenType.IF,
        'then': TokenType.THEN,
        'else': TokenType.ELSE,
        'otherwise': TokenType.ELSE,
        'repeat': TokenType.REPEAT,
        'times': TokenType.TIMES,
        'is': TokenType.IS,
        'equals': TokenType.EQUALS,
        'greater': TokenType.GREATER,
        'less': TokenType.LESS,
        'than': TokenType.THAN,
        'true': TokenType.BOOLEAN,
        'false': TokenType.BOOLEAN,
        'yes': TokenType.BOOLEAN,
        'no': TokenType.BOOLEAN,
    }

    def __init__(self, text: str):
        self.text = text.lower()
        self.pos = 0
        self.line = 1

    def current_char(self) -> str:
        return self.text[self.pos] if self.pos < len(self.text) else ''

    def advance(self):
        if self.current_char() == '\n':
            self.line += 1
        self.pos += 1

    def skip_whitespace(self):
        while self.current_char() in ' \t\r':
            self.advance()

    def read_number(self) -> Token:
        result = ''
        while self.current_char().isdigit() or self.current_char() == '.':
            result += self.current_char()
            self.advance()
        return Token(TokenType.NUMBER, result, self.line)

    def read_string(self) -> Token:
        quote = self.current_char()
        self.advance()  # Skip opening quote
        result = ''
        while self.current_char() and self.current_char() != quote:
            result += self.current_char()
            self.advance()
        if self.current_char() == quote:
            self.advance()  # Skip closing quote
        return Token(TokenType.STRING, result, self.line)

    def read_word(self) -> Token:
        result = ''
        while self.current_char().isalnum() or self.current_char() == '_':
            result += self.current_char()
            self.advance()
        token_type = self.KEYWORDS.get(result, TokenType.IDENTIFIER)
        return Token(token_type, result, self.line)

    def tokenize(self) -> List[Token]:
        tokens = []
        while self.pos < len(self.text):
            self.skip_whitespace()
            if not self.current_char():
                break
            char = self.current_char()
            if char.isdigit():
                tokens.append(self.read_number())
            elif char in '"\'':
                tokens.append(self.read_string())
            elif char.isalpha() or char == '_':
                tokens.append(self.read_word())
            elif char == '\n':
                tokens.append(Token(TokenType.NEWLINE, char, self.line))
                self.advance()
            else:
                self.advance()  # Skip unknown characters
        tokens.append(Token(TokenType.EOF, '', self.line))
        return tokens


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.current_token = tokens[0] if tokens else None

    def advance(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]

    def skip_newlines(self):
        while self.current_token and self.current_token.type == TokenType.NEWLINE:
            self.advance()

    def expect(self, token_type: TokenType) -> Token:
        if self.current_token and self.current_token.type == token_type:
            token = self.current_token
            self.advance()
            return token
        raise SyntaxError(f"Expected {token_type}, got {self.current_token.type if self.current_token else 'EOF'}")

    def parse(self) -> List[Dict]:
        statements = []
        while self.current_token and self.current_token.type != TokenType.EOF:
            self.skip_newlines()
            if self.current_token and self.current_token.type != TokenType.EOF:
                stmt = self.parse_statement()
                if stmt:
                    statements.append(stmt)
        return statements

    def parse_statement(self) -> Dict:
        if not self.current_token:
            return None
        token_type = self.current_token.type
        if token_type == TokenType.CREATE:
            return self.parse_create()
        elif token_type == TokenType.SET:
            return self.parse_set()
        elif token_type == TokenType.DISPLAY:
            return self.parse_display()
        elif token_type == TokenType.ADD:
            return self.parse_arithmetic('add')
        elif token_type == TokenType.SUBTRACT:
            return self.parse_arithmetic('subtract')
        elif token_type == TokenType.IF:
            return self.parse_if()
        elif token_type == TokenType.REPEAT:
            return self.parse_repeat()
        else:
            raise SyntaxError(f"Unexpected token: {token_type}")

    def parse_create(self) -> Dict:
        self.advance()  # CREATE
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.TO)
        value = self.parse_expression()
        return {'type': 'create', 'name': name, 'value': value}

    def parse_set(self) -> Dict:
        self.advance()  # SET
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.TO)
        value = self.parse_expression()
        return {'type': 'set', 'name': name, 'value': value}

    def parse_display(self) -> Dict:
        self.advance()  # DISPLAY
        value = self.parse_expression()
        return {'type': 'display', 'value': value}

    def parse_arithmetic(self, op: str) -> Dict:
        self.advance()  # ADD/SUBTRACT
        left = self.parse_expression()
        while (self.current_token and
               self.current_token.type == TokenType.IDENTIFIER and
               self.current_token.value in ['and', 'from']):
            self.advance()
        right = self.parse_expression()
        return {'type': 'arithmetic', 'op': op, 'left': left, 'right': right}

    def parse_if(self) -> Dict:
        self.advance()  # IF
        condition = self.parse_condition()
        self.expect(TokenType.THEN)
        self.skip_newlines()
        then_stmt = self.parse_statement()
        else_stmt = None
        if self.current_token and self.current_token.type == TokenType.ELSE:
            self.advance()
            self.skip_newlines()
            else_stmt = self.parse_statement()
        return {'type': 'if', 'condition': condition, 'then': then_stmt, 'else': else_stmt}

    def parse_repeat(self) -> Dict:
        self.advance()  # REPEAT
        count = self.parse_expression()
        self.expect(TokenType.TIMES)
        self.skip_newlines()
        body = self.parse_statement()
        return {'type': 'repeat', 'count': count, 'body': body}

    def parse_condition(self) -> Dict:
        left = self.parse_expression()
        if self.current_token and self.current_token.type == TokenType.IS:
            self.advance()  # Skip optional 'is'
        if self.current_token.type == TokenType.EQUALS:
            self.advance()
            op = '=='
        elif self.current_token.type == TokenType.GREATER:
            self.advance()
            if self.current_token and self.current_token.type == TokenType.THAN:
                self.advance()
            op = '>'
        elif self.current_token.type == TokenType.LESS:
            self.advance()
            if self.current_token and self.current_token.type == TokenType.THAN:
                self.advance()
            op = '<'
        else:
            raise SyntaxError(f"Expected comparison operator")
        right = self.parse_expression()
        return {'type': 'condition', 'left': left, 'op': op, 'right': right}

    def parse_expression(self) -> Dict:
        if not self.current_token:
            raise SyntaxError("Expected expression")
        if self.current_token.type == TokenType.NUMBER:
            value = float(self.current_token.value) if '.' in self.current_token.value else int(
                self.current_token.value)
            self.advance()
            return {'type': 'number', 'value': value}
        elif self.current_token.type == TokenType.STRING:
            value = self.current_token.value
            self.advance()
            return {'type': 'string', 'value': value}
        elif self.current_token.type == TokenType.BOOLEAN:
            value = self.current_token.value.lower() in ('true', 'yes')
            self.advance()
            return {'type': 'boolean', 'value': value}
        elif self.current_token.type == TokenType.IDENTIFIER:
            value = self.current_token.value
            self.advance()
            return {'type': 'identifier', 'value': value}
        else:
            raise SyntaxError(f"Unexpected token in expression: {self.current_token.type}")


class Interpreter:
    def __init__(self):
        self.variables = {}
        self.output = []

    def execute(self, statements: List[Dict]) -> Dict[str, Any]:
        self.output = []
        self.variables = {}
        try:
            for stmt in statements:
                self.execute_statement(stmt)
            return {
                'success': True,
                'output': self.output,
                'variables': dict(self.variables),
                'error': None
            }
        except Exception as e:
            return {
                'success': False,
                'output': self.output,
                'variables': dict(self.variables),
                'error': str(e)
            }

    def execute_statement(self, stmt: Dict) -> Any:
        stmt_type = stmt['type']
        if stmt_type == 'create':
            value = self.evaluate_expression(stmt['value'])
            self.variables[stmt['name']] = value
            return value
        elif stmt_type == 'set':
            value = self.evaluate_expression(stmt['value'])
            self.variables[stmt['name']] = value
            return value
        elif stmt_type == 'display':
            value = self.evaluate_expression(stmt['value'])
            output = str(value)
            self.output.append(output)
            return value
        elif stmt_type == 'arithmetic':
            left = self.evaluate_expression(stmt['left'])
            right = self.evaluate_expression(stmt['right'])
            if stmt['op'] == 'add':
                result = left + right
            elif stmt['op'] == 'subtract':
                result = left - right
            else:
                raise RuntimeError(f"Unknown arithmetic operation: {stmt['op']}")
            return result
        elif stmt_type == 'if':
            condition = self.evaluate_expression(stmt['condition'])
            if condition:
                return self.execute_statement(stmt['then'])
            elif stmt['else']:
                return self.execute_statement(stmt['else'])
        elif stmt_type == 'repeat':
            count = self.evaluate_expression(stmt['count'])
            if not isinstance(count, (int, float)) or count < 0:
                raise RuntimeError("Repeat count must be a positive number")
            results = []
            for _ in range(int(count)):
                results.append(self.execute_statement(stmt['body']))
            return results
        else:
            raise RuntimeError(f"Unknown statement type: {stmt_type}")

    def evaluate_expression(self, expr: Dict) -> Any:
        expr_type = expr['type']
        if expr_type == 'number':
            return expr['value']
        elif expr_type == 'string':
            return expr['value']
        elif expr_type == 'boolean':
            return expr['value']
        elif expr_type == 'identifier':
            name = expr['value']
            if name not in self.variables:
                raise RuntimeError(f"Undefined variable: {name}")
            return self.variables[name]
        elif expr_type == 'condition':
            left = self.evaluate_expression(expr['left'])
            right = self.evaluate_expression(expr['right'])
            op = expr['op']
            if op == '==':
                return left == right
            elif op == '>':
                return left > right
            elif op == '<':
                return left < right
            else:
                raise RuntimeError(f"Unknown comparison operator: {op}")
        else:
            raise RuntimeError(f"Unknown expression type: {expr_type}")


def main():
    print("Simplified English Programming Language")
    print("=====================================")
    print("Commands: run, help, exit")
    print("=====================================")
    interpreter = Interpreter()
    while True:
        command = input("EEPL> ").strip().lower()
        if command == "exit":
            print("Goodbye!")
            break
        elif command == "help":
            print("\nExample programs:")
            print("CREATE x TO 5")
            print("SET x TO 10")
            print("SET passed TO true")
            print("DISPLAY x")
            print("ADD 3 AND 4")
            print("IF x IS EQUALS 10 THEN DISPLAY \"correct\"")
            print("IF passed IS EQUALS true THEN DISPLAY \"passed\"")
            print("REPEAT 3 TIMES DISPLAY \"hello\"\n")
        elif command == "run":
            print("Enter code (empty line to run):")
            code_lines = []
            while True:
                line = input(">> ")
                if line.strip() == "":
                    break
                code_lines.append(line)
            if code_lines:
                code = "\n".join(code_lines)
                try:
                    lexer = Lexer(code)
                    tokens = lexer.tokenize()
                    print("\nTokens:")
                    for token in tokens:
                        print(token)
                    parser = Parser(tokens)
                    ast = parser.parse()
                    print("\nAST:")
                    for stmt in ast:
                        print(stmt)
                    result = interpreter.execute(ast)
                    if result['output']:
                        print("\nOutput:")
                        for line in result['output']:
                            print(line)
                    if result['variables']:
                        print("\nVariables:")
                        for name, value in result['variables'].items():
                            print(f"{name} = {value}")
                    if not result['success']:
                        print(f"\nError: {result['error']}")
                except Exception as e:
                    print(f"Error: {e}")
        else:
            print("Unknown command. Type 'help' for examples.")


if __name__ == "__main__":
    main()
