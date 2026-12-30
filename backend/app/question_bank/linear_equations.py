from app.question_bank.base import follow_up, initial, right, wrong

SKILL = "linear_equations"
MOVING, STEPS = "linear_moving_terms", "linear_solving_steps"

MISCONCEPTIONS = {
    "constant_moved_without_sign_change": (MOVING, "Moves a number to the other side of the equation without changing its sign."),
    "variable_moved_without_sign_change": (MOVING, "Moves a variable term to the other side without changing its sign."),
    "coefficients_multiplied_when_combining": (STEPS, "Multiplies the coefficients instead of adding them when combining like terms."),
    "subtracted_instead_of_dividing": (STEPS, "Subtracts the coefficient instead of dividing by it."),
    "multiplied_instead_of_dividing": (STEPS, "Multiplies by the coefficient instead of dividing by it."),
    "negative_sign_dropped": (STEPS, "Drops a negative sign when finishing the solution."),
    "negative_coefficient_ignored": (STEPS, "Forgets to divide by -1 when the variable has a negative coefficient."),
}

QUESTIONS = [
    initial("lin-01", 2, r"Solve \(3x+2x-4=16\).",
            r"Combine like terms: \(5x-4=16\). Add 4: \(5x=20\). Divide by 5: \(x=4\).",
            "Combine the x terms first.",
            wrong(r"\(\frac{10}{3}\)", "coefficients_multiplied_when_combining", "3x + 2x is 5x. Add the coefficients, do not multiply them."),
            wrong(r"\(\frac{12}{5}\)", "constant_moved_without_sign_change", "When -4 moves to the other side it becomes +4."),
            right(r"\(4\)"),
            wrong(r"\(15\)", "subtracted_instead_of_dividing", "5x means 5 times x, so divide both sides by 5.")),
    initial("lin-02", 3, r"Solve \(5x-3=2x+9\).",
            r"Subtract \(2x\) from both sides: \(3x-3=9\). Add 3: \(3x=12\). Divide by 3: \(x=4\).",
            "Get all the x terms on one side and the numbers on the other.",
            right(r"\(4\)"),
            wrong(r"\(2\)", "constant_moved_without_sign_change", "When -3 moves to the other side it becomes +3."),
            wrong(r"\(\frac{12}{7}\)", "variable_moved_without_sign_change", "When +2x moves to the other side it becomes -2x."),
            wrong(r"\(9\)", "subtracted_instead_of_dividing", "3x means 3 times x, so divide both sides by 3.")),
    initial("lin-03", 4, r"Solve \(4x+5=x-7\).",
            r"Subtract \(x\) from both sides: \(3x+5=-7\). Subtract 5: \(3x=-12\). Divide by 3: \(x=-4\).",
            "Move the x terms to one side and the numbers to the other. Watch the signs.",
            wrong(r"\(-\frac{2}{3}\)", "constant_moved_without_sign_change", "When +5 moves to the other side it becomes -5."),
            wrong(r"\(-\frac{12}{5}\)", "variable_moved_without_sign_change", "When +x moves to the other side it becomes -x."),
            wrong(r"\(4\)", "negative_sign_dropped", "3x = -12 gives a negative answer. Keep the sign."),
            right(r"\(-4\)")),
    follow_up("lin-fu-01", MOVING, 2, r"Solve \(x+6=2x+1\).",
              r"Subtract \(x\) from both sides: \(6=x+1\). Subtract 1: \(x=5\).",
              "Move the x terms to one side and the numbers to the other.",
              wrong(r"\(-7\)", "constant_moved_without_sign_change", "When +6 moves to the other side it becomes -6."),
              right(r"\(5\)"),
              wrong(r"\(-\frac{5}{3}\)", "variable_moved_without_sign_change", "When +2x moves to the other side it becomes -2x."),
              wrong(r"\(-5\)", "negative_coefficient_ignored", "If you get -x = -5, you still need to divide by -1.")),
    follow_up("lin-fu-02", STEPS, 2, r"Solve \(2x+3x=15\).",
              r"Combine like terms: \(5x=15\). Divide by 5: \(x=3\).",
              "Combine the x terms, then undo the multiplication.",
              wrong(r"\(\frac{5}{2}\)", "coefficients_multiplied_when_combining", "2x + 3x is 5x. Add the coefficients, do not multiply them."),
              wrong(r"\(10\)", "subtracted_instead_of_dividing", "5x means 5 times x, so divide both sides by 5."),
              wrong(r"\(75\)", "multiplied_instead_of_dividing", "Multiplying by 5 does not undo 5x. Divide by 5."),
              right(r"\(3\)")),
]
