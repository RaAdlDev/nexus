from app.question_bank.base import follow_up, initial, right, wrong

SKILL = "multi_step_equations"
DISTRIBUTION, BALANCE = "equation_distribution_errors", "equation_balance_errors"

MISCONCEPTIONS = {
    "incomplete_distribution_in_equation": (DISTRIBUTION, "Multiplies only the first term in the parentheses when solving an equation."),
    "outside_number_added_not_multiplied": (DISTRIBUTION, "Adds the number outside the parentheses instead of multiplying the terms inside."),
    "negative_term_sign_not_distributed": (DISTRIBUTION, "Gets the sign of a subtracted term wrong when distributing in an equation."),
    "operation_applied_to_one_side_only_in_equation": (BALANCE, "Applies an operation to only one side of the equation."),
    "multistep_variable_move_sign_error": (BALANCE, "Moves a variable term across the equals sign without changing its sign."),
    "multistep_constant_move_sign_error": (BALANCE, "Moves a number across the equals sign without changing its sign."),
}

QUESTIONS = [
    initial("mse-01", 3, r"Solve \(2(x+3)=14\).",
            r"Distribute: \(2x+6=14\). Subtract 6: \(2x=8\). Divide by 2: \(x=4\).",
            "Multiply the 2 by both terms in the parentheses first.",
            wrong(r"\(\frac{11}{2}\)", "incomplete_distribution_in_equation", "The 2 multiplies both x and 3, so 2(x + 3) = 2x + 6."),
            wrong(r"\(11\)", "operation_applied_to_one_side_only_in_equation", "If you divide the left side by 2, divide the right side by 2 as well."),
            right(r"\(4\)"),
            wrong(r"\(9\)", "outside_number_added_not_multiplied", "The 2 outside the parentheses multiplies the terms. It is not added.")),
    initial("mse-02", 4, r"Solve \(3(x-2)=2x+5\).",
            r"Distribute: \(3x-6=2x+5\). Subtract \(2x\): \(x-6=5\). Add 6: \(x=11\).",
            "Distribute first, then collect the x terms on one side.",
            right(r"\(11\)"),
            wrong(r"\(7\)", "incomplete_distribution_in_equation", "The 3 multiplies both x and -2, so 3(x - 2) = 3x - 6."),
            wrong(r"\(-1\)", "negative_term_sign_not_distributed", "3 × (-2) is -6, not +6."),
            wrong(r"\(\frac{11}{5}\)", "multistep_variable_move_sign_error", "When +2x moves to the other side it becomes -2x.")),
    initial("mse-03", 5, r"Solve \(2(3x-1)+4=20\).",
            r"Distribute: \(6x-2+4=20\), so \(6x+2=20\). Subtract 2: \(6x=18\). Divide by 6: \(x=3\).",
            "Distribute first. Then combine the numbers before solving.",
            wrong(r"\(\frac{17}{6}\)", "incomplete_distribution_in_equation", "The 2 multiplies both 3x and -1, so 2(3x - 1) = 6x - 2."),
            right(r"\(3\)"),
            wrong(r"\(\frac{7}{3}\)", "negative_term_sign_not_distributed", "2 × (-1) is -2, not +2."),
            wrong(r"\(\frac{11}{3}\)", "operation_applied_to_one_side_only_in_equation", "If you subtract 4 from the left side, subtract 4 from the right side too.")),
    follow_up("mse-fu-01", DISTRIBUTION, 2, r"Solve \(3(x+1)=12\).",
              r"Distribute: \(3x+3=12\). Subtract 3: \(3x=9\). Divide by 3: \(x=3\).",
              "Multiply the 3 by both terms in the parentheses.",
              wrong(r"\(\frac{11}{3}\)", "incomplete_distribution_in_equation", "The 3 multiplies both x and 1, so 3(x + 1) = 3x + 3."),
              wrong(r"\(8\)", "outside_number_added_not_multiplied", "The 3 outside the parentheses multiplies the terms. It is not added."),
              wrong(r"\(11\)", "operation_applied_to_one_side_only_in_equation", "If you divide the left side by 3, divide the right side by 3 as well."),
              right(r"\(3\)")),
    follow_up("mse-fu-02", BALANCE, 2, r"Solve \(2(x+4)=3x\).",
              r"Distribute: \(2x+8=3x\). Subtract \(2x\) from both sides: \(8=x\). So \(x=8\).",
              "Distribute first, then get the x terms on one side.",
              wrong(r"\(-8\)", "multistep_constant_move_sign_error", "When +8 moves to the other side it becomes -8."),
              right(r"\(8\)"),
              wrong(r"\(\frac{8}{5}\)", "multistep_variable_move_sign_error", "When +2x moves to the other side it becomes -2x."),
              wrong(r"\(4\)", "incomplete_distribution_in_equation", "The 2 multiplies both x and 4, so 2(x + 4) = 2x + 8.")),
]
