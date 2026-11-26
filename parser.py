import re

TOKEN_RE = re.compile(r"\s*(?:(\d+(?:\.\d+)?)|([A-Za-z_][A-Za-z0-9_]*)|([+\-*/()]))")

class Parser:
    def __init__(self, expression):
        self.expression = expression
        self.tokens = self.tokenize(expression)
        self.pos = 0
        self.events = []
        self.step = 0

    @staticmethod
    def tokenize(text):
        tokens = []
        i = 0
        while i < len(text):
            if text[i].isspace():
                i += 1
                continue
            m = TOKEN_RE.match(text, i)
            if not m:
                raise ValueError(f"Invalid character: {text[i]!r}")
            number, identifier, operator = m.groups()
            if number:
                tokens.append({"type": "NUMBER", "value": number})
            elif identifier:
                tokens.append({"type": "IDENTIFIER", "value": identifier})
            else:
                tokens.append({"type": operator, "value": operator})
            i = m.end()
        tokens.append({"type": "EOF", "value": "$"})
        return tokens

    def current(self):
        return self.tokens[self.pos]

    def consume(self, expected=None):
        token = self.current()
        if expected and token["type"] != expected:
            raise ValueError(f"Expected {expected}, but found {token['value']!r}")
        self.pos += 1
        self.record(f"Match {token['value']}", token["value"])
        return {"name": token["value"], "children": []}

    def record(self, action, matched=""):
        self.step += 1
        remaining = " ".join(t["value"] for t in self.tokens[self.pos:])
        self.events.append({
            "step": self.step,
            "stack": ["$"] + [action],
            "input": remaining or "$",
            "action": action,
            "matched": matched
        })

    def parse(self):
        self.record("Start parsing")
        tree = self.expression_node()
        if self.current()["type"] != "EOF":
            raise ValueError(f"Unexpected token {self.current()['value']!r}")
        self.consume("EOF")
        self.record("Accept — valid expression")
        return tree

    def expression_node(self):
        self.record("E → T E′")
        left = self.term_node()
        children = [left]
        while self.current()["type"] in ("+", "-"):
            op = self.consume()["name"]
            self.record("E′ → operator T")
            right = self.term_node()
            left = {"name": op, "children": [left, right]}
            children = [left]
        return left

    def term_node(self):
        self.record("T → F T′")
        left = self.factor_node()
        while self.current()["type"] in ("*", "/"):
            op = self.consume()["name"]
            self.record("T′ → operator F")
            right = self.factor_node()
            left = {"name": op, "children": [left, right]}
        return left

    def factor_node(self):
        token = self.current()
        if token["type"] in ("NUMBER", "IDENTIFIER"):
            self.record("F → id / number")
            return self.consume()
        if token["type"] == "(":
            self.record("F → ( E )")
            self.consume("(")
            node = self.expression_node()
            self.consume(")")
            return node
        raise ValueError(f"Expected identifier, number, or '(', but found {token['value']!r}")

def parse_expression(expression):
    if not expression.strip():
        raise ValueError("Please enter an expression.")
    parser = Parser(expression)
    tree = parser.parse()
    tokens = [{"type": t["type"], "value": t["value"]} for t in parser.tokens[:-1]]
    return {"tokens": tokens, "events": parser.events, "tree": tree}
