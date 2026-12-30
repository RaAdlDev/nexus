

SKILL = "distributive_property"

# code: (family, description). A family groups related misconceptions.
NOT_EVERY_TERM, SIGN, OPERATION = "not_applied_to_every_term", "sign_handling", "operation_confusion"
MISCONCEPTIONS = {
    "incomplete_distribution": (NOT_EVERY_TERM, "Applies the outside factor to only one of the terms inside the parentheses."),
    "partial_distribution": (NOT_EVERY_TERM, "Applies the outside factor to some, but not all, terms of a longer expression."),
    "constant_not_distributed": (NOT_EVERY_TERM, "Leaves the constant term unchanged instead of multiplying it by the outside factor."),
    "coefficient_not_applied_to_variable": (NOT_EVERY_TERM, "Multiplies the constant but leaves the variable term unchanged."),
    "negative_sign_not_distributed": (SIGN, "Does not apply a negative outside factor to every term."),
    "negative_coefficient_sign_error": (SIGN, "Applies a negative outside factor to the variable term with the wrong sign."),
    "sign_handling_error": (SIGN, "Changes the sign of a subtracted term while distributing."),
    "negative_sign_not_preserved": (SIGN, "Turns a subtracted term into an added term."),
    "multiplication_addition_confusion": (OPERATION, "Adds the outside number instead of multiplying by it."),
    "all_terms_multiplied": (OPERATION, "Multiplies the outside number and every inside number together instead of distributing."),
}

QUESTIONS = [
    {
        "code": "dist-01", "difficulty": 1, "prompt": r"Simplify the expression \(3(x+4)\).",
        "explanation": r"Multiply 3 by each term inside the parentheses: \(3 \cdot x = 3x\) and \(3 \cdot 4 = 12\). So \(3(x+4) = 3x+12\).",
        "hints": [r"Draw an arrow from the 3 to each term inside the parentheses."],
        "options": [
            (r"\(3x+12\)", True, "", "", []),
            (r"\(3x+4\)", False, "The 3 was multiplied by x but not by 4. It must multiply every term inside the parentheses.",
             "Multiplies the variable but does not multiply the constant.", ["incomplete_distribution"]),
            (r"\(x+12\)", False, "The 3 was multiplied by 4 but not by x. It must multiply the x as well.",
             "Multiplies the constant but leaves the variable unchanged.", ["coefficient_not_applied_to_variable"]),
            (r"\(3x+7\)", False, "The 3 outside the parentheses multiplies the 4; it does not get added to it.",
             "Confuses the multiplication outside the parentheses with addition.", ["multiplication_addition_confusion"]),
        ],
    },
    {
        "code": "dist-02", "difficulty": 2, "prompt": r"Simplify the expression \(5(2x-3)\).",
        "explanation": r"\(5 \cdot 2x = 10x\) and \(5 \cdot (-3) = -15\). So \(5(2x-3) = 10x-15\).",
        "hints": [r"Think of \(2x-3\) as \(2x\) plus \(-3\), and multiply both by 5."],
        "options": [
            (r"\(10x-3\)", False, "The 5 was multiplied by 2x but not by 3.",
             "Multiplies the first term but leaves the second unchanged.", ["incomplete_distribution"]),
            (r"\(2x-15\)", False, "The 5 was multiplied by 3 but not by 2x.",
             "Does not multiply the variable term (2x) by the outside coefficient.", ["coefficient_not_applied_to_variable"]),
            (r"\(10x+15\)", False, r"The subtraction stays a subtraction: \(5 \cdot (-3) = -15\).",
             "Changes the subtraction into addition when distributing.", ["sign_handling_error"]),
            (r"\(10x-15\)", True, "", "", []),
        ],
    },
    {
        "code": "dist-03", "difficulty": 3, "prompt": r"Simplify the expression \(-2(x+6)\).",
        "explanation": r"\((-2) \cdot x = -2x\) and \((-2) \cdot 6 = -12\). So \(-2(x+6) = -2x-12\).",
        "hints": [r"A negative number times a positive number is negative. Apply it to both terms."],
        "options": [
            (r"\(-2x+12\)", False, r"The -2 also multiplies the 6: \((-2) \cdot 6 = -12\), not +12.",
             "Fails to apply the negative sign to the positive constant.", ["negative_sign_not_distributed"]),
            (r"\(2x-12\)", False, r"\((-2) \cdot x\) is \(-2x\), not \(2x\).",
             "Does not correctly apply the negative coefficient to the variable term.", ["negative_coefficient_sign_error"]),
            (r"\(-2x+6\)", False, "The -2 was multiplied by x but not by 6.",
             "Multiplies the first term but leaves the second unchanged.", ["incomplete_distribution"]),
            (r"\(-2x-12\)", True, "", "", []),
        ],
    },
    {
        "code": "dist-04", "difficulty": 3, "prompt": r"Simplify the expression \(4(3a-2b+5)\).",
        "explanation": r"\(4 \cdot 3a = 12a\), \(4 \cdot (-2b) = -8b\) and \(4 \cdot 5 = 20\). So \(4(3a-2b+5) = 12a-8b+20\).",
        "hints": [r"There are three terms inside the parentheses. The 4 multiplies each one."],
        "options": [
            (r"\(12a-2b+20\)", False, r"The 4 must multiply the \(-2b\) term too: \(4 \cdot (-2b) = -8b\).",
             "Fails to multiply the second variable term by the outside coefficient.", ["partial_distribution"]),
            (r"\(12a-8b+20\)", True, "", "", []),
            (r"\(12a+8b+20\)", False, r"The second term stays negative: \(4 \cdot (-2b) = -8b\).",
             "Changes the negative term into a positive term.", ["negative_sign_not_preserved"]),
            (r"\(12a-8b+5\)", False, r"The 4 must multiply the constant too: \(4 \cdot 5 = 20\).",
             "Does not multiply the constant by the outside coefficient.", ["constant_not_distributed"]),
        ],
    },
    {
        "code": "dist-05", "difficulty": 4, "prompt": r"Simplify the expression \(\frac{1}{2}(8x-6)\).",
        "explanation": r"\(\frac{1}{2} \cdot 8x = 4x\) and \(\frac{1}{2} \cdot (-6) = -3\). So \(\frac{1}{2}(8x-6) = 4x-3\).",
        "hints": [r"Multiplying by \(\frac{1}{2}\) is the same as halving each term."],
        "options": [
            (r"\(4x-6\)", False, r"The \(\frac{1}{2}\) was applied to 8x only. It must multiply -6 too.",
             "Applies the fractional coefficient only to the first term.", ["incomplete_distribution"]),
            (r"\(8x-3\)", False, r"The \(\frac{1}{2}\) was applied to -6 only. It must multiply 8x too.",
             "Applies the fraction only to the constant.", ["coefficient_not_applied_to_variable"]),
            (r"\(4x-3\)", True, "", "", []),
            (r"\(4x+3\)", False, r"The sign stays negative: \(\frac{1}{2} \cdot (-6) = -3\).",
             "Changes the negative sign while multiplying by the fraction.", ["sign_handling_error"]),
        ],
    },
    {
        # Given after repeated answers that do not distribute to every term (Stage 5 decides when).
        # A correct answer here suggests the difficulty is with algebraic expressions, not with the arithmetic.
        "code": "dist-confirm-01", "role": "confirmation", "confirms_family": NOT_EVERY_TERM, "difficulty": 1,
        "prompt": r"Calculate \(2(3+4)\).",
        "explanation": r"\(3+4 = 7\) and \(2 \cdot 7 = 14\). Distributing gives the same result: \(2 \cdot 3 + 2 \cdot 4 = 6 + 8 = 14\).",
        "hints": [r"Work out the parentheses first, or multiply 2 by each number inside."],
        "options": [
            (r"\(10\)", False, "The 2 was multiplied by 3 but not by 4. It multiplies both numbers.",
             "Multiplies the first number but leaves the second unchanged.", ["incomplete_distribution"]),
            (r"\(14\)", True, "", "", []),
            (r"\(9\)", False, "The 2 multiplies the numbers; it is not added to them.",
             "Adds all the numbers instead of multiplying.", ["multiplication_addition_confusion"]),
            (r"\(24\)", False, "The 3 and 4 are added inside the parentheses, not multiplied by each other.",
             "Multiplies all three numbers together instead of multiplying the outside number by the sum.", ["all_terms_multiplied"]),
        ],
    },
    {
        # Confirms the sign family with plain numbers.
        "code": "dist-confirm-02", "role": "confirmation", "confirms_family": SIGN, "difficulty": 1,
        "prompt": r"Calculate \(3(5-2)\).",
        "explanation": r"\(5-2 = 3\) and \(3 \cdot 3 = 9\). Distributing gives the same result: \(3 \cdot 5 - 3 \cdot 2 = 15 - 6 = 9\).",
        "hints": [r"Work out the parentheses first, or multiply 3 by each number and keep the subtraction."],
        "options": [
            (r"\(13\)", False, "The 3 was multiplied by 5 but not by 2. It multiplies both numbers.",
             "Multiplies the first number but leaves the second unchanged.", ["incomplete_distribution"]),
            (r"\(9\)", True, "", "", []),
            (r"\(21\)", False, r"The subtraction stays a subtraction: \(3 \cdot 2\) is taken away, not added.",
             "Changes the subtraction into addition when distributing.", ["sign_handling_error"]),
            (r"\(6\)", False, "The 3 multiplies the numbers; it is not added to them.",
             "Adds all the numbers instead of multiplying.", ["multiplication_addition_confusion"]),
        ],
    },
]
