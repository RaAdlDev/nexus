

from app.question_bank.base import follow_up, initial, right, wrong

SKILL = "combining_like_terms"
TERMS, COEFFICIENTS = "unlike_terms_confusion", "coefficient_arithmetic_errors"

MISCONCEPTIONS = {
    "unlike_terms_combined": (TERMS, "Combines terms that have different variables, or a variable and a number."),
    "variable_dropped": (TERMS, "Drops the variable when combining terms."),
    "variables_multiplied_when_combining": (TERMS, "Multiplies the variables instead of keeping them (x + x becomes x squared)."),
    "unlike_terms_multiplied": (TERMS, "Treats a sum of unlike terms as a product."),
    "coefficients_multiplied_instead_of_added": (COEFFICIENTS, "Multiplies the coefficients instead of adding them."),
    "subtracted_term_treated_as_added": (COEFFICIENTS, "Ignores a minus sign and adds the term."),
    "constant_sign_error": (COEFFICIENTS, "Gets the sign wrong when combining the numbers."),
    "subtraction_order_reversed": (COEFFICIENTS, "Reverses the order of a subtraction of coefficients."),
}

QUESTIONS = [
    initial("clt-01", 1, r"Simplify \(3x+2x\).",
            r"Both terms have \(x\), so add the coefficients and keep \(x\): \(3x+2x=5x\).",
            "Think of 3 apples plus 2 apples.",
            wrong(r"\(6x\)", "coefficients_multiplied_instead_of_added", "Add the coefficients: 3 + 2, not 3 × 2."),
            wrong(r"\(5x^2\)", "variables_multiplied_when_combining", "Adding x terms does not multiply the x's. The variable stays x."),
            right(r"\(5x\)"),
            wrong(r"\(5\)", "variable_dropped", "The answer still has x. It is 5 of them.")),
    initial("clt-02", 2, r"Simplify \(4x+3+2x-5\).",
            r"Group the like terms: \((4x+2x)+(3-5)=6x-2\).",
            "Collect the x terms together and the numbers together.",
            wrong(r"\(6x+8\)", "subtracted_term_treated_as_added", "The 5 is subtracted, so it is -5, not +5."),
            right(r"\(6x-2\)"),
            wrong(r"\(4x\)", "unlike_terms_combined", "x terms and plain numbers are not like terms, so they cannot be combined."),
            wrong(r"\(6x+2\)", "constant_sign_error", "3 - 5 is -2, not +2.")),
    initial("clt-03", 3, r"Simplify \(5a-2b+3a+4b\).",
            r"Group the like terms: \((5a+3a)+(-2b+4b)=8a+2b\).",
            "Only terms with the same letter can be combined.",
            right(r"\(8a+2b\)"),
            wrong(r"\(8a+6b\)", "subtracted_term_treated_as_added", "The 2b is subtracted, so it is -2b."),
            wrong(r"\(10ab\)", "unlike_terms_combined", "a terms and b terms are not like terms. They stay separate."),
            wrong(r"\(8a+2\)", "variable_dropped", "The b terms combine to 2b. The letter stays.")),
    follow_up("clt-fu-01", TERMS, 1, r"Simplify \(2x+3\) as far as possible.",
              r"\(2x\) and \(3\) are not like terms (one has \(x\), the other does not), so they cannot be combined. \(2x+3\) is already as simple as it gets.",
              "Can you add x's to plain numbers?",
              wrong(r"\(5x\)", "unlike_terms_combined", "2x and 3 are different kinds of terms, so they cannot be added together."),
              wrong(r"\(5\)", "variable_dropped", "The 2x contains x, so the x cannot just disappear."),
              right(r"\(2x+3\)"),
              wrong(r"\(6x\)", "unlike_terms_multiplied", "The terms are added, not multiplied.")),
    follow_up("clt-fu-02", COEFFICIENTS, 2, r"Simplify \(7x-3x\).",
              r"Subtract the coefficients and keep \(x\): \(7x-3x=4x\).",
              "Think of 7 apples take away 3 apples.",
              wrong(r"\(10x\)", "subtracted_term_treated_as_added", "The minus sign means 3x is taken away."),
              wrong(r"\(-4x\)", "subtraction_order_reversed", "You take 3x away from 7x, so the answer is positive."),
              wrong(r"\(21x\)", "coefficients_multiplied_instead_of_added", "Subtract the coefficients: 7 - 3, not 7 × 3."),
              right(r"\(4x\)")),
]
