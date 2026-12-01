import re

skolem_count = 0
var_count = 0


def tokenize(s):
    pattern = r'<->|->|[∀∃¬∧∨↔~!&|()]|[A-Za-z_][A-Za-z_0-9]*|[,.]'
    return re.findall(pattern, s.replace(" ", ""))


# Parser
class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def eat(self):
        token = self.peek()
        self.pos += 1
        return token

    def parse(self):
        return self.iff()

    def iff(self):
        left = self.imp()

        while self.peek() in ("↔", "<->"):
            self.eat()
            right = self.imp()
            left = ("iff", left, right)

        return left

    def imp(self):
        left = self.or_expr()

        if self.peek() in ("→", "->"):
            self.eat()
            right = self.imp()
            return ("imp", left, right)

        return left

    def or_expr(self):
        left = self.and_expr()

        while self.peek() in ("∨", "|"):
            self.eat()
            right = self.and_expr()
            left = ("or", left, right)

        return left

    def and_expr(self):
        left = self.unary()

        while self.peek() in ("∧", "&"):
            self.eat()
            right = self.unary()
            left = ("and", left, right)

        return left

    def unary(self):

        token = self.peek()

        if token in ("¬", "~", "!"):
            self.eat()
            return ("not", self.unary())

        if token in ("∀", "∃"):
            quantifier = self.eat()
            variable = self.eat()

            if self.peek() == ".":
                self.eat()

            return (
                "forall" if quantifier == "∀" else "exists",
                variable,
                self.unary()
            )

        if token == "(":
            self.eat()
            result = self.parse()

            if self.peek() == ")":
                self.eat()

            return result

        name = self.eat()

        if self.peek() == "(":
            self.eat()
            args = []

            while self.peek() != ")":
                args.append(self.eat())

                if self.peek() == ",":
                    self.eat()

            self.eat()
            return ("atom", name, args)

        return ("atom", name, [])


# Step 1: Eliminate implications
def eliminate_imp(f):

    op = f[0]

    if op == "imp":
        a = eliminate_imp(f[1])
        b = eliminate_imp(f[2])
        return ("or", ("not", a), b)

    if op == "iff":
        a = eliminate_imp(f[1])
        b = eliminate_imp(f[2])

        return (
            "and",
            ("or", ("not", a), b),
            ("or", ("not", b), a)
        )

    if op in ("and", "or"):
        return (op, eliminate_imp(f[1]), eliminate_imp(f[2]))

    if op == "not":
        return ("not", eliminate_imp(f[1]))

    if op in ("forall", "exists"):
        return (op, f[1], eliminate_imp(f[2]))

    return f


# Step 2: Move negations inward
def move_negations(f, neg=False):

    op = f[0]

    if op == "not":
        return move_negations(f[1], not neg)

    if op == "atom":
        if neg:
            return ("not", f)
        return f

    if op in ("and", "or"):

        new_op = op

        if neg:
            new_op = "or" if op == "and" else "and"

        return (
            new_op,
            move_negations(f[1], neg),
            move_negations(f[2], neg)
        )

    if op in ("forall", "exists"):

        if neg:
            new_op = "exists" if op == "forall" else "forall"
        else:
            new_op = op

        return (
            new_op,
            f[1],
            move_negations(f[2], neg)
        )

    return f


# Step 3: Standardize variables apart
def standardize(f, mapping=None):

    global var_count

    if mapping is None:
        mapping = {}

    op = f[0]

    if op == "atom":

        args = [mapping.get(x, x) for x in f[2]]

        return ("atom", f[1], args)

    if op == "not":
        return ("not", standardize(f[1], mapping))

    if op in ("and", "or"):

        return (
            op,
            standardize(f[1], mapping.copy()),
            standardize(f[2], mapping.copy())
        )

    if op in ("forall", "exists"):

        var_count += 1
        new_var = f"{f[1]}_{var_count}"

        new_mapping = mapping.copy()
        new_mapping[f[1]] = new_var

        return (
            op,
            new_var,
            standardize(f[2], new_mapping)
        )

    return f


# Step 4: Move quantifiers to the front
def prenex(f):

    op = f[0]

    if op in ("forall", "exists"):
        inner = prenex(f[2])

        if inner[0] in ("and", "or"):
            return (op, f[1], inner)

        return (op, f[1], inner)

    if op in ("and", "or"):

        left = prenex(f[1])
        right = prenex(f[2])

        if left[0] in ("forall", "exists"):
            return (
                left[0],
                left[1],
                prenex((op, left[2], right))
            )

        if right[0] in ("forall", "exists"):
            return (
                right[0],
                right[1],
                prenex((op, left, right[2]))
            )

        return (op, left, right)

    return f


# Substitute variables
def substitute(f, variable, value):

    op = f[0]

    if op == "atom":

        args = [
            value if x == variable else x
            for x in f[2]
        ]

        return ("atom", f[1], args)

    if op == "not":
        return ("not", substitute(f[1], variable, value))

    if op in ("and", "or"):
        return (
            op,
            substitute(f[1], variable, value),
            substitute(f[2], variable, value)
        )

    if op in ("forall", "exists"):

        if f[1] == variable:
            return f

        return (
            op,
            f[1],
            substitute(f[2], variable, value)
        )

    return f


# Step 5: Skolemization
def skolemize(f, universals=None):

    global skolem_count

    if universals is None:
        universals = []

    op = f[0]

    if op == "forall":
        return skolemize(
            f[2],
            universals + [f[1]]
        )

    if op == "exists":

        skolem_count += 1

        if universals:
            value = "f" + str(skolem_count) + (
                "(" + ",".join(universals) + ")"
            )
        else:
            value = "c" + str(skolem_count)

        new_f = substitute(f[2], f[1], value)

        return skolemize(new_f, universals)

    if op in ("and", "or"):
        return (
            op,
            skolemize(f[1], universals),
            skolemize(f[2], universals)
        )

    return f


# Step 6: Distribute OR over AND
def distribute(f):

    op = f[0]

    if op in ("and", "or"):

        a = distribute(f[1])
        b = distribute(f[2])

        if op == "or":

            if a[0] == "and":
                return distribute((
                    "and",
                    ("or", a[1], b),
                    ("or", a[2], b)
                ))

            if b[0] == "and":
                return distribute((
                    "and",
                    ("or", a, b[1]),
                    ("or", a, b[2])
                ))

        return (op, a, b)

    return f


# Step 7: Display CNF
def display(f):

    op = f[0]

    if op == "atom":

        if f[2]:
            return f[1] + "(" + ", ".join(f[2]) + ")"

        return f[1]

    if op == "not":
        return "¬" + display(f[1])

    if op == "and":
        return "(" + display(f[1]) + " ∧ " + display(f[2]) + ")"

    if op == "or":
        return "(" + display(f[1]) + " ∨ " + display(f[2]) + ")"

    if op in ("forall", "exists"):
        symbol = "∀" if op == "forall" else "∃"
        return symbol + f[1] + " " + display(f[2])

    return str(f)


# Main CNF conversion
def convert_to_cnf(expression):

    global skolem_count, var_count

    skolem_count = 0
    var_count = 0

    tokens = tokenize(expression)

    parser = Parser(tokens)

    f = parser.parse()

    f = eliminate_imp(f)

    f = move_negations(f)

    f = standardize(f)

    f = prenex(f)

    f = skolemize(f)

    f = distribute(f)

    return display(f)


# Main program


test_cases = [
    "P(x) -> Q(x)",
    "~(P(x) & Q(x))",
    "∀x ∃y Loves(x,y)",
    "∀x (P(x) -> ∃y (Q(y) & R(x,y)))",
    "P(x) <-> Q(x)"
]

for i, expression in enumerate(test_cases, 1):

    print("\n====================================")
    print("TEST CASE", i)
    print("====================================")

    print("Enter First Order Logic Expression: ", end="")
    print(expression)

    result = convert_to_cnf(expression)

    print("\nCNF Expression:")
    print(result)

    print("====================================")