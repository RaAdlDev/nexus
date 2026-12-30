from app.question_bank.base import follow_up, initial, right, wrong

SKILL = "integer_operations"
SIGNS, CHOICE = "integer_sign_rules", "integer_operation_choice"

MISCONCEPTIONS = {
    "wrong_sign_in_mixed_addition": (SIGNS, "Gives the answer the wrong sign when adding numbers with different signs."),
    "adds_sizes_when_signs_differ": (SIGNS, "Adds the sizes of the numbers when the signs are different."),
    "signs_ignored": (SIGNS, "Ignores the signs and calculates with the sizes only."),
    "negative_product_sign_error": (SIGNS, "Gets the sign wrong when multiplying by a negative number."),
    "subtracting_a_negative_error": (SIGNS, "Treats subtracting a negative number as subtracting a positive number."),
    "multiplies_instead_of_adding_integers": (CHOICE, "Multiplies the numbers when they should be added."),
    "adds_instead_of_multiplying_integers": (CHOICE, "Adds the numbers when they should be multiplied."),
    "left_to_right_evaluation": (CHOICE, "Calculates strictly from left to right and ignores that multiplication comes first."),
}

QUESTIONS = [
    initial("int-01", 1, r"Calculate \(-7+3\).",
            r"The signs are different, so subtract the sizes: \(7-3=4\). The larger size belongs to \(-7\), so the answer is negative: \(-7+3=-4\).",
            "Picture a number line: start at -7 and move 3 steps to the right.",
            wrong(r"\(4\)", "wrong_sign_in_mixed_addition", "The size is right, but the answer takes the sign of the number with the larger size, which is -7."),
            right(r"\(-4\)"),
            wrong(r"\(-10\)", "adds_sizes_when_signs_differ", "When the signs are different, subtract the sizes instead of adding them."),
            wrong(r"\(-21\)", "multiplies_instead_of_adding_integers", "The question asks you to add, not to multiply.")),
    initial("int-02", 2, r"Calculate \(6+2\times(-3)\).",
            r"Multiply first: \(2\times(-3)=-6\). Then add: \(6+(-6)=0\).",
            "Multiplication is done before addition.",
            right(r"\(0\)"),
            wrong(r"\(-24\)", "left_to_right_evaluation", "Multiplication comes before addition, so do 2 × (-3) first."),
            wrong(r"\(12\)", "negative_product_sign_error", "A positive number times a negative number is negative."),
            wrong(r"\(5\)", "adds_instead_of_multiplying_integers", "The 2 and the -3 are multiplied, not added.")),
    initial("int-03", 3, r"Calculate \(-3-4\times(-2)\).",
            r"Multiply first: \(4\times(-2)=-8\). Then \(-3-(-8)=-3+8=5\).",
            "Subtracting a negative number is the same as adding a positive number.",
            wrong(r"\(14\)", "left_to_right_evaluation", "Multiplication comes before subtraction, so do 4 × (-2) first."),
            wrong(r"\(-11\)", "subtracting_a_negative_error", "Subtracting -8 is the same as adding 8."),
            wrong(r"\(-5\)", "wrong_sign_in_mixed_addition", "-3 + 8 has the larger size on the positive number, so the answer is positive."),
            right(r"\(5\)")),
    follow_up("int-fu-01", SIGNS, 1,
              r"The temperature is \(-5\) degrees and rises by 8 degrees. What is the new temperature in degrees?",
              r"Start at \(-5\) and go up 8: \(-5+8=3\).",
              "Picture a thermometer, or count up from -5.",
              wrong(r"\(-3\)", "wrong_sign_in_mixed_addition", "Going up 8 from -5 passes zero, so the answer is positive."),
              wrong(r"\(-13\)", "adds_sizes_when_signs_differ", "The temperature rises, so it moves towards zero, not away from it."),
              right(r"\(3\)"),
              wrong(r"\(13\)", "signs_ignored", "The -5 is below zero, so it is not the same as +5.")),
    follow_up("int-fu-02", CHOICE, 2, r"Calculate \(3+4\times5\).",
              r"Multiply first: \(4\times5=20\). Then add: \(3+20=23\).",
              "Do the multiplication before the addition.",
              wrong(r"\(35\)", "left_to_right_evaluation", "Multiplication comes before addition, so do 4 × 5 first."),
              right(r"\(23\)"),
              wrong(r"\(12\)", "adds_instead_of_multiplying_integers", "The 4 and the 5 are multiplied, not added."),
              wrong(r"\(60\)", "multiplies_instead_of_adding_integers", "Only 4 × 5 is multiplied. The 3 is added.")),
]
