"""Initial curriculum. Prerequisites are a DRAFT: subject teachers should review them.

Each skill is (slug, name, description, [slugs of required skills]).
"""

CURRICULUM = [
    {
        "slug": "mathematics",
        "name": "Mathematics",
        "topics": {
            "Arithmetic": [
                ("integer_operations", "Integer operations",
                 "Add, subtract, multiply and divide positive and negative whole numbers.", []),
                ("fractions", "Fractions",
                 "Understand, compare and calculate with fractions.", ["integer_operations"]),
                ("percentages", "Percentages",
                 "Express and calculate parts of a whole as percentages.", ["fractions"]),
            ],
            "Algebra": [
                ("variables", "Variables",
                 "Use letters to represent unknown or changing quantities.", ["integer_operations"]),
                ("combining_like_terms", "Combining like terms",
                 "Simplify expressions such as 3x + 2x - 4 + 1.", ["variables", "integer_operations"]),
                ("distributive_property", "Distributive property",
                 "Multiply a number across every term in parentheses, as in 2(x + 5) = 2x + 10.",
                 ["variables", "integer_operations"]),
                ("inverse_operations", "Inverse operations",
                 "Undo addition with subtraction and multiplication with division.", ["integer_operations"]),
                ("linear_equations", "Linear equations",
                 "Solve equations such as 3x + 2 = 11.", ["variables", "inverse_operations"]),
                ("multi_step_equations", "Multi-step equations",
                 "Solve equations that need several steps, such as 2(x + 5) - 3 = 3x - 1.",
                 ["distributive_property", "combining_like_terms", "inverse_operations"]),
                ("factoring", "Factoring",
                 "Rewrite an expression as a product of simpler expressions.", ["distributive_property"]),
                ("quadratic_equations", "Quadratic equations",
                 "Solve equations such as x^2 - 5x + 6 = 0.", ["linear_equations", "factoring"]),
            ],
            "Geometry": [
                ("angles", "Angles", "Measure angles and use the angle relationships of lines.", []),
                ("triangles", "Triangles", "Classify triangles and use their angle properties.", ["angles"]),
                ("area_and_volume", "Area and volume",
                 "Calculate the area of flat shapes and the volume of solids.",
                 ["triangles", "integer_operations"]),
            ],
        },
    },
    {
        "slug": "physics",
        "name": "Physics",
        "topics": {
            "Mechanics": [
                ("units_and_measurements", "Units and measurements",
                 "Use SI units, prefixes and unit conversions.", []),
                ("distance_and_displacement", "Distance and displacement",
                 "Tell apart the length of a path from the change in position.",
                 ["units_and_measurements"]),
                ("velocity", "Velocity",
                 "Calculate how fast and in which direction position changes.",
                 ["distance_and_displacement"]),
                ("acceleration", "Acceleration", "Calculate how quickly velocity changes.", ["velocity"]),
                ("newtons_laws", "Newton's laws",
                 "Relate force, mass and acceleration.", ["acceleration"]),
            ],
            "Electricity": [
                ("electric_charge", "Electric charge",
                 "Describe positive and negative charge and how charges interact.", []),
                ("voltage", "Voltage", "Understand electric potential difference.", ["electric_charge"]),
                ("current", "Current", "Understand the flow of electric charge.", ["electric_charge"]),
                ("resistance", "Resistance",
                 "Relate voltage, current and resistance.", ["voltage", "current"]),
            ],
        },
    },
    {
        "slug": "chemistry",
        "name": "Chemistry",
        "topics": {
            "Atomic structure": [
                ("protons", "Protons", "Describe the charge and location of protons.", []),
                ("neutrons", "Neutrons", "Describe the charge and location of neutrons.", []),
                ("electrons", "Electrons", "Describe the charge and arrangement of electrons.", []),
                ("atomic_number", "Atomic number",
                 "Identify an element by its number of protons.", ["protons"]),
                ("periodic_table", "Periodic table",
                 "Use the layout of the periodic table to read an element's properties.", ["atomic_number"]),
            ],
            "Chemical reactions": [
                ("chemical_equations", "Chemical equations",
                 "Read and write equations with reactants and products.", ["atomic_number"]),
                ("conservation_of_mass", "Conservation of mass",
                 "Explain why atoms are neither created nor destroyed in a reaction.",
                 ["chemical_equations"]),
                ("balancing_equations", "Balancing equations",
                 "Add coefficients so both sides have the same atoms.",
                 ["chemical_equations", "conservation_of_mass"]),
            ],
            "Stoichiometry": [
                ("moles", "Moles", "Use the mole as a unit for counting particles.", ["atomic_number"]),
                ("molar_mass", "Molar mass",
                 "Convert between mass and moles.", ["moles", "periodic_table"]),
                ("mole_ratios", "Mole ratios",
                 "Use balanced equations to relate amounts of substances.", ["moles", "balancing_equations"]),
            ],
        },
    },
]
