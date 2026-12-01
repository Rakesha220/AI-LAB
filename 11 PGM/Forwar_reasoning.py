import re


# Convert predicate into name and arguments
def parse_atom(atom):
    match = re.match(r'(\w+)\((.*?)\)', atom)

    if not match:
        return atom, []

    name = match.group(1)
    args = [x.strip() for x in match.group(2).split(',')]

    return name, args


# Check whether a term is a variable
def is_variable(x):
    return len(x) == 1 and x.islower()


# Unification
def unify(pattern, fact, substitution):

    p_name, p_args = parse_atom(pattern)
    f_name, f_args = parse_atom(fact)

    if p_name != f_name or len(p_args) != len(f_args):
        return None

    theta = substitution.copy()

    for p, f in zip(p_args, f_args):

        if p in theta:
            if theta[p] != f:
                return None

        elif is_variable(p):
            theta[p] = f

        elif p != f:
            return None

    return theta


# Apply substitution
def apply_substitution(expression, theta):

    name, args = parse_atom(expression)

    new_args = [theta.get(x, x) for x in args]

    return name + "(" + ", ".join(new_args) + ")"


# Find all possible matches for rule premises
def find_matches(premises, facts):

    substitutions = [{}]

    for premise in premises:

        new_substitutions = []

        for theta in substitutions:

            updated = apply_substitution(premise, theta)

            for fact in facts:

                result = unify(updated, fact, theta)

                if result is not None:
                    new_substitutions.append(result)

        substitutions = new_substitutions

        if not substitutions:
            return []

    return substitutions


# Forward chaining algorithm
def forward_chain(facts, rules, query):

    known_facts = list(facts)

    print("\nInitial Knowledge Base:")
    for fact in known_facts:
        print(fact)

    # Check whether query already exists
    if any(unify(query, fact, {}) is not None for fact in known_facts):
        print("\nQuery already exists in Knowledge Base.")
        print("PROVED")
        return known_facts

    while True:

        new_fact_added = False

        for premises, conclusion in rules:

            substitutions = find_matches(premises, known_facts)

            for theta in substitutions:

                new_fact = apply_substitution(conclusion, theta)

                if new_fact not in known_facts:

                    known_facts.append(new_fact)

                    print("\nDerived Fact:", new_fact)

                    new_fact_added = True

                    if unify(query, new_fact, {}) is not None:
                        print("\nQuery:", query)
                        print("PROVED")
                        return known_facts

        # Check query against all known facts
        if any(unify(query, fact, {}) is not None for fact in known_facts):
            print("\nQuery:", query)
            print("PROVED")
            return known_facts

        if not new_fact_added:
            break

    print("\nQuery:", query)
    print("NOT PROVED")

    return known_facts


# Main program - All 5 Test Cases

test_cases = [

    {
        "facts": ["Human(Socrates)"],
        "rules": [
            ([ "Human(x)" ], "Mortal(x)")
        ],
        "query": "Mortal(Socrates)"
    },

    {
        "facts": ["Parent(John, Mary)"],
        "rules": [
            (["Parent(x, y)"], "Ancestor(x, y)")
        ],
        "query": "Ancestor(John, Mary)"
    },

    {
        "facts": [
            "Parent(John, Mary)",
            "Parent(Mary, Alice)"
        ],
        "rules": [
            (["Parent(x, y)"], "Ancestor(x, y)"),
            (
                ["Parent(x, y)", "Ancestor(y, z)"],
                "Ancestor(x, z)"
            )
        ],
        "query": "Ancestor(John, Alice)"
    },

    {
        "facts": [
            "Student(Ravi)",
            "Enrolled(Ravi)"
        ],
        "rules": [
            (["Student(x)"], "Person(x)")
        ],
        "query": "Student(Ravi)"
    },

    {
        "facts": ["Human(Plato)"],
        "rules": [
            (["Human(x)"], "Mortal(x)")
        ],
        "query": "Doctor(Plato)"
    }

]


# Execute all test cases

for i, test in enumerate(test_cases, 1):

    print("\n======================================")
    print("TEST CASE", i)
    print("======================================")

    print("\nInput:")

    print("Facts:")
    for fact in test["facts"]:
        print(fact)

    print("\nRules:")

    for j, (premises, conclusion) in enumerate(test["rules"], 1):
        print(
            "R" + str(j) + ": " +
            " AND ".join(premises) +
            " -> " + conclusion
        )

    print("\nQuery:", test["query"])

    print("\nForward Reasoning:")

    forward_chain(
        test["facts"],
        test["rules"],
        test["query"]
    )

    print("\n======================================")