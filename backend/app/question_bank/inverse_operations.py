from app.question_bank.base import follow_up, initial, right, wrong

SKILL = "inverse_operations"
WRONG_OPERATION, BALANCE = "inverse_wrong_operation", "inverse_balance_and_order"

MISCONCEPTIONS = {
    "same_operation_repeated": (WRONG_OPERATION, "Repeats the same operation instead of undoing it."),
    "multiplication_used_to_undo_addition": (WRONG_OPERATION, "Uses multiplication to undo addition."),
    "subtraction_used_to_undo_multiplication": (WRONG_OPERATION, "Uses subtraction to undo multiplication."),
    "operation_applied_to_one_side_only": (BALANCE, "Applies an operation to only one side of the equation."),
    "inverse_operations_in_wrong_order": (BALANCE, "Undoes the operations in the wrong order."),
    "solution_stopped_after_one_step": (BALANCE, "Stops after the first step and gives the in-between value as the answer."),
}

QUESTIONS = [
    initial("inv-01", 1, r"Solve \(x+7=15\).",
            r"Undo adding 7 by subtracting 7 from both sides: \(x=15-7=8\).",
            "What undoes adding 7?",
            wrong(r"\(22\)", "same_operation_repeated", "Adding 7 again does not undo it. Subtract 7 instead."),
            wrong(r"\(105\)", "multiplication_used_to_undo_addition", "Addition is undone by subtraction, not by multiplication."),
            wrong(r"\(15\)", "operation_applied_to_one_side_only", "Whatever you do to one side, you must do to the other side too."),
            right(r"\(8\)")),
    initial("inv-02", 2, r"Solve \(4x=28\).",
            r"Undo multiplying by 4 by dividing both sides by 4: \(x=28\div4=7\).",
            "What undoes multiplying by 4?",
            right(r"\(7\)"),
            wrong(r"\(112\)", "same_operation_repeated", "Multiplying by 4 again does not undo it. Divide by 4 instead."),
            wrong(r"\(24\)", "subtraction_used_to_undo_multiplication", "Multiplication is undone by division, not by subtraction."),
            wrong(r"\(28\)", "operation_applied_to_one_side_only", "Whatever you do to one side, you must do to the other side too.")),
    initial("inv-03", 3, r"Solve \(3x+2=20\).",
            r"Undo the operations in reverse order. Subtract 2: \(3x=18\). Then divide by 3: \(x=6\).",
            "Undo the adding first, then the multiplying.",
            wrong(r"\(\frac{22}{3}\)", "same_operation_repeated", "Adding 2 again does not undo it. Subtract 2 instead."),
            right(r"\(6\)"),
            wrong(r"\(\frac{14}{3}\)", "inverse_operations_in_wrong_order", "First undo the +2, then undo the × 3."),
            wrong(r"\(18\)", "solution_stopped_after_one_step", "That is the value of 3x. You still need to find x.")),
    follow_up("inv-fu-01", WRONG_OPERATION, 1, r"Solve \(x+4=10\).",
              r"Undo adding 4 by subtracting 4 from both sides: \(x=10-4=6\).",
              "What undoes adding 4?",
              wrong(r"\(14\)", "same_operation_repeated", "Adding 4 again does not undo it. Subtract 4 instead."),
              wrong(r"\(40\)", "multiplication_used_to_undo_addition", "Addition is undone by subtraction, not by multiplication."),
              right(r"\(6\)"),
              wrong(r"\(10\)", "operation_applied_to_one_side_only", "Whatever you do to one side, you must do to the other side too.")),
    follow_up("inv-fu-02", BALANCE, 2, r"Solve \(2x+1=9\).",
              r"Subtract 1 from both sides: \(2x=8\). Then divide both sides by 2: \(x=4\).",
              "Undo the +1 first, then the × 2.",
              wrong(r"\(8\)", "solution_stopped_after_one_step", "That is the value of 2x. You still need to find x."),
              wrong(r"\(5\)", "same_operation_repeated", "Adding 1 again does not undo it. Subtract 1 instead."),
              wrong(r"\(\frac{7}{2}\)", "inverse_operations_in_wrong_order", "First undo the +1, then undo the × 2."),
              right(r"\(4\)")),
]
