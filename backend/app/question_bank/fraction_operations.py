

from app.question_bank.base import follow_up, initial, right, wrong

SKILL = "fraction_operations"
ADDING, MULDIV = "fraction_adding_subtracting", "fraction_multiplying_dividing"

MISCONCEPTIONS = {
    "adds_numerators_and_denominators": (ADDING, "Adds the numerators and adds the denominators."),
    "common_denominator_not_scaled": (ADDING, "Uses a common denominator but does not change the numerators to match."),
    "subtracts_numerators_and_denominators": (ADDING, "Subtracts the numerators and subtracts the denominators."),
    "multiplies_denominators_when_adding": (ADDING, "Adds the numerators but multiplies the denominators."),
    "fraction_multiplied_instead_of_added": (MULDIV, "Multiplies the fractions when they should be added."),
    "fraction_added_instead_of_multiplied": (MULDIV, "Adds the fractions when they should be multiplied."),
    "fraction_divided_instead_of_multiplied": (MULDIV, "Divides the fractions when they should be multiplied."),
    "division_without_inverting": (MULDIV, "Multiplies by the second fraction instead of its inverse when dividing."),
    "inverts_first_fraction": (MULDIV, "Inverts the first fraction instead of the second when dividing."),
}

QUESTIONS = [
    initial("frac-01", 2, r"Calculate \(\frac{1}{2}+\frac{1}{3}\).",
            r"The common denominator is 6. \(\frac{1}{2}=\frac{3}{6}\) and \(\frac{1}{3}=\frac{2}{6}\), so \(\frac{3}{6}+\frac{2}{6}=\frac{5}{6}\).",
            "First write both fractions with the same denominator.",
            wrong(r"\(\frac{2}{5}\)", "adds_numerators_and_denominators", "Fractions are added with a common denominator. The denominators are not added."),
            wrong(r"\(\frac{2}{6}\)", "common_denominator_not_scaled", "When the denominator changes to 6, the numerators must change too."),
            right(r"\(\frac{5}{6}\)"),
            wrong(r"\(\frac{1}{6}\)", "fraction_multiplied_instead_of_added", "The question asks you to add, not to multiply.")),
    initial("frac-02", 3, r"Calculate \(\frac{2}{3}\times\frac{3}{4}\).",
            r"Multiply the numerators and the denominators: \(\frac{2\times3}{3\times4}=\frac{6}{12}=\frac{1}{2}\).",
            "To multiply fractions, multiply across the top and across the bottom.",
            right(r"\(\frac{1}{2}\)"),
            wrong(r"\(\frac{5}{7}\)", "adds_numerators_and_denominators", "To multiply, multiply the numerators and multiply the denominators."),
            wrong(r"\(\frac{17}{12}\)", "fraction_added_instead_of_multiplied", "The question asks you to multiply, not to add."),
            wrong(r"\(\frac{8}{9}\)", "fraction_divided_instead_of_multiplied", "That is the result of dividing. The question asks you to multiply.")),
    initial("frac-03", 4, r"Calculate \(\frac{3}{4}\div\frac{1}{2}\).",
            r"Dividing by a fraction is the same as multiplying by its inverse: \(\frac{3}{4}\times\frac{2}{1}=\frac{6}{4}=\frac{3}{2}\).",
            "Keep the first fraction, change the division to multiplication, and flip the second fraction.",
            wrong(r"\(\frac{3}{8}\)", "division_without_inverting", "To divide, multiply by the inverse of the second fraction."),
            wrong(r"\(\frac{2}{3}\)", "inverts_first_fraction", "Flip the second fraction, not the first."),
            wrong(r"\(1\)", "subtracts_numerators_and_denominators", "Fractions are not divided by subtracting the numerators and denominators."),
            right(r"\(\frac{3}{2}\)")),
    follow_up("frac-fu-01", ADDING, 1, r"Calculate \(\frac{1}{5}+\frac{2}{5}\).",
              r"The denominators are already the same, so add the numerators and keep the denominator: \(\frac{1+2}{5}=\frac{3}{5}\).",
              "When the denominators match, only the numerators are added.",
              wrong(r"\(\frac{3}{10}\)", "adds_numerators_and_denominators", "The denominator tells the size of the pieces. It stays the same when you add."),
              right(r"\(\frac{3}{5}\)"),
              wrong(r"\(\frac{2}{25}\)", "fraction_multiplied_instead_of_added", "The question asks you to add, not to multiply."),
              wrong(r"\(\frac{3}{25}\)", "multiplies_denominators_when_adding", "The denominator stays 5. It is not multiplied.")),
    follow_up("frac-fu-02", MULDIV, 2, r"Calculate \(\frac{1}{2}\times\frac{1}{4}\).",
              r"Multiply the numerators and the denominators: \(\frac{1\times1}{2\times4}=\frac{1}{8}\).",
              "Multiply across the top and across the bottom.",
              right(r"\(\frac{1}{8}\)"),
              wrong(r"\(\frac{3}{4}\)", "fraction_added_instead_of_multiplied", "The question asks you to multiply, not to add."),
              wrong(r"\(2\)", "fraction_divided_instead_of_multiplied", "That is the result of dividing. The question asks you to multiply."),
              wrong(r"\(\frac{2}{6}\)", "adds_numerators_and_denominators", "To multiply, multiply the numerators and multiply the denominators.")),
]
