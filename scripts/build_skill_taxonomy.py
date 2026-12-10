"""SKILL-R2A/R3A: read-only candidate taxonomy and structural coverage.

Topic mappings are NOT independently approved micro-skill equivalences.
Preserve raw bank/skill and question identities; do not use candidate IDs for
runtime mastery or exam coverage claims until semantic review is complete.
Run: python3 scripts/build_skill_taxonomy.py --output /tmp/skill-taxonomy.json
"""
import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from audit_skill_coverage import ROOT, SOURCE, audit, localized
from validate_canonical_bank import duplicate_fingerprint, KNOWN_EXACT_DUPLICATES

MATH_TOPICS = {
    "ALG": ("linear_equations", "linear_equations_two_variables",
            "linear_functions", "systems_of_equations", "linear_inequalities"),
    "ADV": ("equivalent_expressions", "quadratics", "polynomial_functions",
            "exponential_functions", "rational_expressions_equations",
            "radicals_and_radical_equations", "absolute_value",
            "nonlinear_functions", "nonlinear_equations_systems"),
    "PSD": ("ratios_rates_units", "percentages", "one_variable_statistics",
            "two_variable_data_scatterplots", "probability_conditional_probability",
            "sampling_margin_of_error", "observational_studies_experiments"),
    "GEO": ("lines_angles_triangles", "area_volume",
            "right_triangles_trigonometry", "circles"),
}
DRILL_DOMAINS = {"da": "ALG", "dv": "ADV", "dp": "PSD", "dg": "GEO"}
RW_TOPICS = {
    "central_ideas": ("central", "central_ideas"),
    "textual_evidence": ("textual_evidence", "command_of_evidence_textual"),
    "quantitative_evidence": ("quantitative_evidence", "command_of_evidence_quantitative"),
    "inferences": ("inference", "inferences"),
    "words_in_context": ("words", "words_in_context"),
    "text_structure_purpose": ("purpose", "structure", "text_structure_purpose"),
    "cross_text_connections": ("cross_text", "cross_text_connections"),
    "transitions": ("transition", "transitions"),
    "rhetorical_synthesis": ("synthesis", "rhetorical_synthesis"),
    "boundaries": ("boundaries",),
    "form_structure_sense": ("form", "form_structure_sense"),
}
RW_ALIAS = {alias: topic for topic, aliases in RW_TOPICS.items() for alias in aliases}
# Author-reviewed topic candidates; not approved micro-skill equivalences.
FOUNDATION_TOPICS = set(["fractions","decimals","integers","order_operations","divisibility","ratios","rates","percent","equations","expressions","geometry","coordinates","patterns","statistics","probability","roots"])
SAT_MATH_TOPICS = {
    "linear": "math.alg.linear_equations",
    "identity": "math.alg.linear_equations",
    "slope": "math.alg.linear_functions",
    "intercept": "math.alg.linear_functions",
    "parallel": "math.alg.linear_functions",
    "perpendicular": "math.alg.linear_functions",
    "function_a": "math.alg.linear_functions",
    "function_b": "math.alg.linear_functions",
    "systems_x": "math.alg.systems_of_equations",
    "systems_y": "math.alg.systems_of_equations",
    "systems_parameter": "math.alg.systems_of_equations",
    "intersection": "math.alg.systems_of_equations",
    "inequality": "math.alg.linear_inequalities",
    "inequality_max": "math.alg.linear_inequalities",
    "larger_root": "math.adv.quadratics",
    "no_real_roots": "math.adv.quadratics",
    "minimum": "math.adv.quadratics",
    "maximum": "math.adv.quadratics",
    "nonnegative_root": "math.adv.quadratics",
    "parameter_a": "math.adv.quadratics",
    "coefficient": "math.adv.equivalent_expressions",
    "polynomial_a": "math.adv.polynomial_functions",
    "growth": "math.adv.exponential_functions",
    "exponential_t": "math.adv.exponential_functions",
    "exponential_b": "math.adv.exponential_functions",
    "rational": "math.adv.rational_expressions_equations",
    "radical": "math.adv.radicals_and_radical_equations",
    "smaller_root": "math.adv.absolute_value",
    "sum_x": "math.adv.nonlinear_equations_systems",
    "intersections": "math.adv.nonlinear_equations_systems",
    "rate": "math.psd.ratios_rates_units",
    "percent": "math.psd.percentages",
    "mean": "math.psd.one_variable_statistics",
    "range": "math.psd.one_variable_statistics",
    "weighted_mean": "math.psd.one_variable_statistics",
    "residual": "math.psd.two_variable_data_scatterplots",
    "conditional": "math.psd.probability_conditional_probability",
    "sampling": "math.psd.sampling_margin_of_error",
    "margin": "math.psd.sampling_margin_of_error",
    "angle": "math.geo.lines_angles_triangles",
    "similarity": "math.geo.lines_angles_triangles",
    "leg": "math.geo.right_triangles_trigonometry",
    "sin": "math.geo.right_triangles_trigonometry",
    "radians": "math.geo.right_triangles_trigonometry",
    "sector": "math.geo.circles",
    "radius": "math.geo.circles",
    "cylinder": "math.geo.area_volume",
    "volume_ratio": "math.geo.area_volume"
}
# Preserve the raw group; classify ambiguous items explicitly, never by name alone.
SPLIT_CANDIDATES = {
    ("sm", "inequality_count"): {
        "R13-SM-016": "math.alg.linear_inequalities",
        "R13-SM-039": "math.adv.absolute_value",
    },
    ("sm", "simplify"): {
        "R13-SM-029": "math.adv.rational_expressions_equations",
        "R13-SM-030": "math.adv.equivalent_expressions",
    },
}
# Topic-level author mapping based on the stems of all 124 mixed/timed items.
# Distinct source groups remain distinct until micro-skill review.
MIXED_TIMED_TOPICS = {
    "mm": {
        "Linear equation": "math.alg.linear_equations",
        "Infinite solutions": "math.alg.linear_equations",
        "Number of solutions": "math.alg.linear_equations",
        "Slope": "math.alg.linear_functions",
        "y-intercept": "math.alg.linear_functions",
        "Equation of a line": "math.alg.linear_functions",
        "x-intercept": "math.alg.linear_equations_two_variables",
        "Parallel lines": "math.alg.linear_functions",
        "Perpendicular lines": "math.alg.linear_functions",
        "Linear system": "math.alg.systems_of_equations",
        "System number of solutions": "math.alg.systems_of_equations",
        "Inequality": "math.alg.linear_inequalities",
        "Word problem / inequality": "math.alg.linear_inequalities",
        "Inequality in two variables": "math.alg.linear_inequalities",
        "Linear function": "math.alg.linear_functions",
        "Slope interpretation": "math.alg.linear_functions",
        "Parameter / infinite solutions": "math.alg.linear_equations",
        "Word problem": "math.alg.linear_equations",
        "Quadratic roots": "math.adv.quadratics",
        "Vertex": "math.adv.quadratics",
        "Discriminant / parameter": "math.adv.quadratics",
        "Factoring": "math.adv.equivalent_expressions",
        "Equivalent expressions": "math.adv.rational_expressions_equations",
        "Factor theorem": "math.adv.polynomial_functions",
        "Remainder theorem": "math.adv.polynomial_functions",
        "Exponential growth": "math.adv.exponential_functions",
        "Exponential decay": "math.adv.exponential_functions",
        "Exponential equation": "math.adv.exponential_functions",
        "Rational equation": "math.adv.rational_expressions_equations",
        "Rational restrictions": "math.adv.rational_expressions_equations",
        "Radical equation": "math.adv.radicals_and_radical_equations",
        "Extraneous solution": "math.adv.radicals_and_radical_equations",
        "Absolute value": "math.adv.absolute_value",
        "Nonlinear system": "math.adv.nonlinear_equations_systems",
        "Line-parabola intersections": "math.adv.nonlinear_equations_systems",
        "Quadratic representation": "math.adv.quadratics",
        "Parameter / roots": "math.adv.quadratics",
        "Rational + quadratic reasoning": "math.adv.rational_expressions_equations",
        "Ratio": "math.psd.ratios_rates_units",
        "Unit rate": "math.psd.ratios_rates_units",
        "Unit conversion": "math.psd.ratios_rates_units",
        "Percentage increase": "math.psd.percentages",
        "Reverse percentage": "math.psd.percentages",
        "Percent change": "math.psd.percentages",
        "Mean": "math.psd.one_variable_statistics",
        "Missing value from mean": "math.psd.one_variable_statistics",
        "Median": "math.psd.one_variable_statistics",
        "IQR": "math.psd.one_variable_statistics",
        "Standard deviation": "math.psd.one_variable_statistics",
        "Scatterplot association": "math.psd.two_variable_data_scatterplots",
        "Linear model": "math.psd.two_variable_data_scatterplots",
        "Residual": "math.psd.two_variable_data_scatterplots",
        "Probability": "math.psd.probability_conditional_probability",
        "Conditional probability": "math.psd.probability_conditional_probability",
        "Sampling": "math.psd.sampling_margin_of_error",
        "Margin of error": "math.psd.sampling_margin_of_error",
        "Sample size / margin of error": "math.psd.sampling_margin_of_error",
        "Experiment / causation": "math.psd.observational_studies_experiments",
        "Rectangle area": "math.geo.area_volume",
        "Perimeter": "math.geo.area_volume",
        "Triangle area": "math.geo.area_volume",
        "Surface area": "math.geo.area_volume",
        "Circle circumference": "math.geo.circles",
        "Circle area": "math.geo.circles",
        "Arc length": "math.geo.circles",
        "Sector area": "math.geo.circles",
        "Tangent": "math.geo.circles",
        "Circle equation": "math.geo.circles",
        "Completing the square": "math.geo.circles",
        "Triangle angles": "math.geo.lines_angles_triangles",
        "Exterior angle": "math.geo.lines_angles_triangles",
        "Similar triangles": "math.geo.lines_angles_triangles",
        "Pythagorean theorem": "math.geo.right_triangles_trigonometry",
        "45-45-90 triangle": "math.geo.right_triangles_trigonometry",
        "30-60-90 triangle": "math.geo.right_triangles_trigonometry",
        "Sine": "math.geo.right_triangles_trigonometry",
        "Complementary trig": "math.geo.right_triangles_trigonometry",
        "Degrees/radians": "math.geo.right_triangles_trigonometry"
    },
    "tm": {
        "Linear equation": "math.alg.linear_equations",
        "Slope": "math.alg.linear_functions",
        "Linear equation/function": "math.alg.linear_functions",
        "System of equations": "math.alg.systems_of_equations",
        "Linear inequality": "math.alg.linear_inequalities",
        "Factoring": "math.adv.equivalent_expressions",
        "Quadratic roots": "math.adv.quadratics",
        "Vertex": "math.adv.quadratics",
        "Exponential equation": "math.adv.exponential_functions",
        "Exponential decay": "math.adv.exponential_functions",
        "Radical equation": "math.adv.radicals_and_radical_equations",
        "Rational restriction": "math.adv.rational_expressions_equations",
        "Percent decrease": "math.psd.percentages",
        "Mean / outlier": "math.psd.one_variable_statistics",
        "Margin of error": "math.psd.sampling_margin_of_error",
        "Pythagorean theorem": "math.geo.right_triangles_trigonometry",
        "30-60-90 triangle": "math.geo.right_triangles_trigonometry",
        "Circle area": "math.geo.circles",
        "Circle equation": "math.geo.circles",
        "Linear model": "math.alg.linear_functions",
        "Discriminant / parameter": "math.adv.quadratics",
        "Experiment design": "math.psd.observational_studies_experiments",
        "Linear parameter / infinite solutions": "math.alg.linear_equations",
        "Perpendicular lines": "math.alg.linear_functions",
        "Linear system": "math.alg.systems_of_equations",
        "Linear inequality / word problem": "math.alg.linear_inequalities",
        "Linear function from two points": "math.alg.linear_functions",
        "Quadratic vertex": "math.adv.quadratics",
        "Roots / coefficient relationships": "math.adv.quadratics",
        "Factor theorem / parameter": "math.adv.polynomial_functions",
        "Exponential growth": "math.adv.exponential_functions",
        "Equivalent exponential expression": "math.adv.exponential_functions",
        "Rational equation": "math.adv.rational_expressions_equations",
        "Radical equation / extraneous candidate": "math.adv.radicals_and_radical_equations",
        "Absolute-value inequality": "math.adv.absolute_value",
        "Weighted mean": "math.psd.one_variable_statistics",
        "Probability without replacement": "math.psd.probability_conditional_probability",
        "Sample size / margin of error": "math.psd.sampling_margin_of_error",
        "Residual": "math.psd.two_variable_data_scatterplots",
        "Similar triangles": "math.geo.lines_angles_triangles",
        "Circle / distance": "math.geo.circles",
        "Arc length in radians": "math.geo.circles",
        "Trigonometry": "math.geo.right_triangles_trigonometry"
    }
}
# CS topic candidates: all source groups inspected; no cross-topic mastery merges.
CS_TOPICS = {
    "information_units": "cs.data.units",
    "byte_bit_reverse": "cs.data.units",
    "decimal_storage_units": "cs.data.units",
    "binary": "cs.data.number_representation",
    "binary_addition": "cs.data.number_representation",
    "hexadecimal": "cs.data.number_representation",
    "binary_carry_trace": "cs.data.number_representation",
    "binary_place_value_zero": "cs.data.number_representation",
    "hexadecimal_bit_width": "cs.data.number_representation",
    "image_storage": "cs.data.media_encoding",
    "pixel_coordinates": "cs.data.media_encoding",
    "color_depth": "cs.data.media_encoding",
    "packed_bitmap_rows": "cs.data.media_encoding",
    "audio_pcm_storage": "cs.data.media_encoding",
    "text_encoding": "cs.data.text_encoding",
    "compression_ratio": "cs.data.compression",
    "files": "cs.data.files",
    "variables": "cs.programming.variables",
    "python_reassignment": "cs.programming.variables",
    "integer_arithmetic": "cs.programming.arithmetic",
    "integer_division": "cs.programming.arithmetic",
    "python_precedence": "cs.programming.arithmetic",
    "integer_division_capacity": "cs.programming.arithmetic",
    "bitmask_and": "cs.programming.arithmetic",
    "loops": "cs.programming.control_flow",
    "conditionals": "cs.programming.control_flow",
    "nested_loops": "cs.programming.control_flow",
    "loop_accumulator": "cs.programming.control_flow",
    "while_trace": "cs.programming.control_flow",
    "python_repeat_constant": "cs.programming.control_flow",
    "python_break": "cs.programming.control_flow",
    "python_continue": "cs.programming.control_flow",
    "lists": "cs.programming.collections",
    "list_mutation": "cs.programming.collections",
    "python_dictionary_count": "cs.programming.collections",
    "python_slice_step": "cs.programming.collections",
    "python_list_alias": "cs.programming.collections",
    "string_slicing": "cs.programming.strings",
    "python_string_length": "cs.programming.strings",
    "functions": "cs.programming.functions",
    "function_scope": "cs.programming.functions",
    "python_function_composition": "cs.programming.functions",
    "debugging": "cs.programming.debugging",
    "logic": "cs.logic.boolean",
    "boolean_truth_table": "cs.logic.boolean",
    "boolean_not": "cs.logic.boolean",
    "logic_or_count": "cs.logic.boolean",
    "logic_xor_count": "cs.logic.boolean",
    "logic_boundary_interval": "cs.logic.boolean",
    "logic_demorgan_count": "cs.logic.boolean",
    "algorithm_complexity": "cs.algorithms.search",
    "algorithms": "cs.algorithms.search",
    "binary_search_steps": "cs.algorithms.search",
    "bubble_sort_pass": "cs.algorithms.sort",
    "algorithm_insertion_shift": "cs.algorithms.sort",
    "euclid_algorithm_trace": "cs.algorithms.numeric",
    "prefix_sum_trace": "cs.algorithms.numeric",
    "stack_lifo": "cs.algorithms.data_structures",
    "queue_fifo": "cs.algorithms.data_structures",
    "spreadsheet_relative_reference": "cs.spreadsheets.references",
    "spreadsheet_absolute_reference": "cs.spreadsheets.references",
    "spreadsheet_relative_column": "cs.spreadsheets.references",
    "spreadsheet_mixed_reference": "cs.spreadsheets.references",
    "spreadsheets": "cs.spreadsheets.aggregation",
    "spreadsheet_sum": "cs.spreadsheets.aggregation",
    "spreadsheet_count": "cs.spreadsheets.aggregation",
    "spreadsheet_average": "cs.spreadsheets.aggregation",
    "spreadsheet_min_max": "cs.spreadsheets.aggregation",
    "spreadsheet_product": "cs.spreadsheets.aggregation",
    "spreadsheet_countif": "cs.spreadsheets.aggregation",
    "spreadsheet_sumif": "cs.spreadsheets.aggregation",
    "spreadsheet_weighted_average": "cs.spreadsheets.aggregation",
    "spreadsheet_if": "cs.spreadsheets.conditionals",
    "databases": "cs.databases.relational",
    "sql": "cs.databases.filtering",
    "sql_where_and": "cs.databases.filtering",
    "sql_aggregation": "cs.databases.aggregation",
    "sql_null_count": "cs.databases.aggregation",
    "sql_grouping": "cs.databases.aggregation",
    "sql_distinct_count": "cs.databases.aggregation",
    "sql_having_count": "cs.databases.aggregation",
    "sql_join_cardinality": "cs.databases.joins",
    "sql_left_join_unmatched": "cs.databases.joins",
    "hardware": "cs.systems.hardware",
    "networking": "cs.networking.protocols",
    "https_scope": "cs.networking.protocols",
    "network_transfer": "cs.networking.transfer",
    "cybersecurity": "cs.security.account",
    "account_mfa": "cs.security.account",
    "least_privilege": "cs.security.account",
    "backup_recovery": "cs.security.recovery",
    "data_privacy": "cs.security.privacy",
    "ai_privacy_prompt": "cs.security.privacy",
    "ai_literacy": "cs.ai.literacy",
    "ai_learning_scaffold": "cs.ai.literacy",
    "ai_train_test_leakage": "cs.ai.evaluation",
    "ai_accuracy_imbalance": "cs.ai.evaluation"
}
# English grammar candidates preserve level, tense and form as distinct raw groups.
ENGLISH_FOUNDATION_TOPICS = {
    "articles": "english.grammar.nouns.articles",
    "indefinite_article_sound": "english.grammar.nouns.articles",
    "irregular_plural": "english.grammar.nouns.plurals",
    "plural_spelling": "english.grammar.nouns.plurals",
    "plural_es": "english.grammar.nouns.plurals",
    "possessives": "english.grammar.nouns.possession",
    "possessive_noun": "english.grammar.nouns.possession",
    "possessive_pronouns": "english.grammar.nouns.possession",
    "plural_possessive": "english.grammar.nouns.possession",
    "demonstratives": "english.grammar.nouns.determiners",
    "countability": "english.grammar.nouns.determiners",
    "quantifiers_uncountable": "english.grammar.nouns.determiners",
    "quantifiers_negative_any": "english.grammar.nouns.determiners",
    "few_little": "english.grammar.nouns.determiners",
    "both_neither": "english.grammar.nouns.determiners",
    "countable_how_many": "english.grammar.nouns.determiners",
    "pronouns": "english.grammar.nouns.pronouns",
    "object_pronouns": "english.grammar.nouns.pronouns",
    "reflexive_pronouns": "english.grammar.nouns.pronouns",
    "substitute_ones": "english.grammar.nouns.pronouns",
    "ordinal_numbers": "english.grammar.nouns.numbers",
    "to_be": "english.grammar.verbs.be",
    "to_be_question": "english.grammar.verbs.be",
    "subject_verb_be": "english.grammar.verbs.be",
    "there_is_are": "english.grammar.verbs.be",
    "short_answers": "english.grammar.verbs.be",
    "present_simple": "english.grammar.verbs.present_simple",
    "present_simple_negative": "english.grammar.verbs.present_simple",
    "present_simple_question": "english.grammar.verbs.present_simple",
    "frequency_adverbs": "english.grammar.verbs.present_simple",
    "frequency_questions": "english.grammar.verbs.present_simple",
    "stative_verb": "english.grammar.verbs.present_simple",
    "present_continuous": "english.grammar.verbs.present_continuous",
    "past_simple": "english.grammar.verbs.past_simple",
    "past_simple_question": "english.grammar.verbs.past_simple",
    "past_simple_negative": "english.grammar.verbs.past_simple",
    "past_simple_irregular": "english.grammar.verbs.past_simple",
    "past_time_ago": "english.grammar.verbs.past_simple",
    "past_continuous": "english.grammar.verbs.past_continuous",
    "future": "english.grammar.verbs.future",
    "going_to_evidence": "english.grammar.verbs.future",
    "future_continuous": "english.grammar.verbs.future",
    "future_perfect": "english.grammar.verbs.future",
    "present_perfect": "english.grammar.verbs.present_perfect",
    "present_perfect_since": "english.grammar.verbs.present_perfect",
    "present_perfect_yet": "english.grammar.verbs.present_perfect",
    "present_perfect_continuous": "english.grammar.verbs.present_perfect",
    "past_perfect": "english.grammar.verbs.past_perfect",
    "past_perfect_continuous": "english.grammar.verbs.past_perfect",
    "modals": "english.grammar.verbs.modals",
    "modals_permission": "english.grammar.verbs.modals",
    "modal_prohibition_vs_absence_obligation": "english.grammar.verbs.modals",
    "obligation_past": "english.grammar.verbs.modals",
    "can_ability": "english.grammar.verbs.modals",
    "modal_perfect": "english.grammar.verbs.modal_perfect",
    "modal_perfect_unnecessary": "english.grammar.verbs.modal_perfect",
    "negative_past_deduction": "english.grammar.verbs.modal_perfect",
    "passive_present": "english.grammar.verbs.passive",
    "passive_past": "english.grammar.verbs.passive",
    "modal_passive": "english.grammar.verbs.passive",
    "passive_reporting_perfect_infinitive": "english.grammar.verbs.passive",
    "passive_present_perfect": "english.grammar.verbs.passive",
    "gerund": "english.grammar.verbs.verb_patterns",
    "infinitive": "english.grammar.verbs.verb_patterns",
    "gerund_after_preposition": "english.grammar.verbs.verb_patterns",
    "verb_pattern_stop": "english.grammar.verbs.verb_patterns",
    "remember_gerund": "english.grammar.verbs.verb_patterns",
    "be_used_to_gerund": "english.grammar.verbs.verb_patterns",
    "used_to": "english.grammar.verbs.verb_patterns",
    "causative_have": "english.grammar.verbs.causative",
    "imperatives": "english.grammar.verbs.imperatives",
    "affirmative_imperative": "english.grammar.verbs.imperatives",
    "first_conditional": "english.grammar.clauses.conditionals",
    "second_conditional": "english.grammar.clauses.conditionals",
    "third_conditional": "english.grammar.clauses.conditionals",
    "mixed_conditional": "english.grammar.clauses.conditionals",
    "inversion_had_conditional": "english.grammar.clauses.conditionals",
    "inversion_were_to": "english.grammar.clauses.conditionals",
    "relative_clause": "english.grammar.clauses.relative",
    "relative_clauses": "english.grammar.clauses.relative",
    "nonrestrictive_relative": "english.grammar.clauses.relative",
    "reduced_relative": "english.grammar.clauses.relative",
    "relative_adverb_where": "english.grammar.clauses.relative",
    "formal_preposition_relative": "english.grammar.clauses.relative",
    "reported_speech": "english.grammar.clauses.reported",
    "reported_questions": "english.grammar.clauses.reported",
    "reported_command": "english.grammar.clauses.reported",
    "nominal_clause": "english.grammar.clauses.nominal",
    "nominal_what_clause": "english.grammar.clauses.nominal",
    "concession": "english.grammar.clauses.concession",
    "contrast_concession": "english.grammar.clauses.concession",
    "concessive_adverbial_clause": "english.grammar.clauses.concession",
    "connectors": "english.grammar.clauses.connectors",
    "future_time_clause": "english.grammar.clauses.time",
    "purpose_so_that": "english.grammar.clauses.purpose",
    "participle_clause": "english.grammar.clauses.participle",
    "participle_perfect": "english.grammar.clauses.participle",
    "wish_past": "english.grammar.clauses.wish_preference",
    "wish_present_state": "english.grammar.clauses.wish_preference",
    "would_rather_other_subject": "english.grammar.clauses.wish_preference",
    "inversion": "english.grammar.syntax.inversion",
    "inversion_negative": "english.grammar.syntax.inversion",
    "not_only_inversion": "english.grammar.syntax.inversion",
    "no_sooner_inversion": "english.grammar.syntax.inversion",
    "cleft_sentence": "english.grammar.syntax.emphasis",
    "parallelism": "english.grammar.syntax.parallelism",
    "subjunctive": "english.grammar.syntax.subjunctive",
    "wh_question_place": "english.grammar.syntax.questions",
    "question_tag": "english.grammar.syntax.questions",
    "whose_question": "english.grammar.syntax.questions",
    "embedded_question_order": "english.grammar.syntax.questions",
    "so_agreement": "english.grammar.syntax.agreement",
    "comparatives": "english.grammar.modifiers.comparison",
    "superlatives": "english.grammar.modifiers.comparison",
    "equal_comparison": "english.grammar.modifiers.comparison",
    "comparative_adverb": "english.grammar.modifiers.comparison",
    "comparative_correlative": "english.grammar.modifiers.comparison",
    "too_enough": "english.grammar.modifiers.degree",
    "enough_infinitive": "english.grammar.modifiers.degree",
    "adjectives_ed_ing": "english.grammar.modifiers.adjectives",
    "adverb_manner": "english.grammar.modifiers.adverbs",
    "prepositions_time": "english.grammar.prepositions.time",
    "prepositions_duration": "english.grammar.prepositions.time",
    "preposition_weekday": "english.grammar.prepositions.time",
    "prepositions_place": "english.grammar.prepositions.place",
    "preposition_transport": "english.grammar.prepositions.transport",
    "indirect_object_preposition": "english.grammar.prepositions.complements"
}
ENGLISH_DIAGNOSTIC_TOPICS = {
    "de": {
        "EN-A1-02": "english.grammar.verbs.present_simple",
        "EN-B1-03": "english.grammar.clauses.conditionals",
        "EN-B2-02": "english.grammar.clauses.conditionals"
    },
    "pi": {
        "EN-A1-01": "english.grammar.verbs.be",
        "EN-A2-02": "english.grammar.verbs.past_simple"
    }
}
SPLIT_CANDIDATES.update({
    ("de", "EN-A1-03"): {"D1-EN-A1-03-Q1":"english.grammar.nouns.articles","D1-EN-A1-03-Q2":"english.grammar.nouns.plurals","D1-EN-A1-03-Q3":"english.grammar.nouns.determiners","D1-EN-A1-03-Q4":"english.grammar.nouns.articles","D1-EN-A1-03-Q5":"english.grammar.nouns.articles"},
    ("de", "EN-A1-04"): {"D1-EN-A1-04-Q1":"english.grammar.verbs.be","D1-EN-A1-04-Q2":"english.grammar.verbs.be","D1-EN-A1-04-Q3":"english.grammar.prepositions.place","D1-EN-A1-04-Q4":"english.grammar.verbs.be","D1-EN-A1-04-Q5":"english.grammar.verbs.be"},
    ("de", "EN-A1-05"): {"D1-EN-A1-05-Q1":"english.grammar.nouns.possession","D1-EN-A1-05-Q2":"english.grammar.nouns.possession","D1-EN-A1-05-Q3":"english.grammar.verbs.modals","D1-EN-A1-05-Q4":"english.grammar.syntax.questions","D1-EN-A1-05-Q5":"english.grammar.verbs.present_simple"},
    ("de", "EN-A2-01"): {"D1-EN-A2-01-Q1":"english.grammar.verbs.present_simple","D1-EN-A2-01-Q2":"english.grammar.verbs.present_continuous","D1-EN-A2-01-Q3":"english.grammar.verbs.present_continuous","D1-EN-A2-01-Q4":"english.grammar.verbs.present_simple","D1-EN-A2-01-Q5":"english.grammar.verbs.present_continuous"},
    ("de", "EN-A2-03"): {"D1-EN-A2-03-Q1":"english.grammar.verbs.future","D1-EN-A2-03-Q2":"english.grammar.verbs.future","D1-EN-A2-03-Q3":"english.grammar.verbs.future","D1-EN-A2-03-Q4":"english.grammar.verbs.future","D1-EN-A2-03-Q5":"english.grammar.clauses.conditionals"},
    ("de", "EN-A2-04"): {"D1-EN-A2-04-Q1":"english.grammar.nouns.determiners","D1-EN-A2-04-Q2":"english.grammar.nouns.determiners","D1-EN-A2-04-Q3":"english.grammar.modifiers.comparison","D1-EN-A2-04-Q4":"english.grammar.modifiers.comparison","D1-EN-A2-04-Q5":"english.grammar.modifiers.comparison"},
    ("de", "EN-A2-05"): {"D1-EN-A2-05-Q1":"english.grammar.verbs.modals","D1-EN-A2-05-Q2":"english.grammar.verbs.modals","D1-EN-A2-05-Q3":"english.grammar.verbs.modals","D1-EN-A2-05-Q4":"english.grammar.clauses.conditionals","D1-EN-A2-05-Q5":"english.grammar.clauses.connectors"},
    ("de", "EN-B1-02"): {"D1-EN-B1-02-Q1":"english.grammar.verbs.past_continuous","D1-EN-B1-02-Q2":"english.grammar.verbs.past_continuous","D1-EN-B1-02-Q3":"english.grammar.verbs.past_simple","D1-EN-B1-02-Q4":"english.grammar.verbs.past_continuous","D1-EN-B1-02-Q5":"english.grammar.verbs.past_continuous"},
    ("de", "EN-B1-04"): {"D1-EN-B1-04-Q1":"english.grammar.clauses.relative","D1-EN-B1-04-Q2":"english.grammar.clauses.relative","D1-EN-B1-04-Q3":"english.grammar.verbs.passive","D1-EN-B1-04-Q4":"english.grammar.verbs.passive","D1-EN-B1-04-Q5":"english.grammar.clauses.relative"},
    ("de", "EN-B1-05"): {"D1-EN-B1-05-Q1":"english.grammar.clauses.reported","D1-EN-B1-05-Q2":"english.grammar.clauses.reported","D1-EN-B1-05-Q3":"english.grammar.verbs.verb_patterns","D1-EN-B1-05-Q4":"english.grammar.verbs.verb_patterns","D1-EN-B1-05-Q5":"english.grammar.clauses.reported"},
    ("de", "EN-B2-01"): {"D1-EN-B2-01-Q1":"english.grammar.verbs.past_perfect","D1-EN-B2-01-Q2":"english.grammar.verbs.future","D1-EN-B2-01-Q3":"english.grammar.verbs.past_perfect","D1-EN-B2-01-Q4":"english.grammar.verbs.past_perfect","D1-EN-B2-01-Q5":"english.grammar.verbs.past_perfect"},
    ("de", "EN-B2-03"): {"D1-EN-B2-03-Q1":"english.grammar.verbs.causative","D1-EN-B2-03-Q2":"english.grammar.verbs.passive","D1-EN-B2-03-Q3":"english.grammar.verbs.causative","D1-EN-B2-03-Q4":"english.grammar.verbs.passive","D1-EN-B2-03-Q5":"english.grammar.verbs.passive"},
    ("de", "EN-B2-05"): {"D1-EN-B2-05-Q1":"english.grammar.clauses.concession","D1-EN-B2-05-Q2":"english.grammar.clauses.concession","D1-EN-B2-05-Q3":"english.grammar.syntax.inversion","D1-EN-B2-05-Q4":"english.grammar.syntax.inversion","D1-EN-B2-05-Q5":"english.grammar.syntax.emphasis"},
    ("pi", "EN-B1-01"): {"D1-EN-B1-01-Q1":"english.grammar.verbs.present_perfect","D1-EN-B1-01-Q2":"english.grammar.verbs.past_simple","D1-EN-B1-01-Q3":"english.grammar.verbs.present_perfect","D1-EN-B1-01-Q4":"english.grammar.verbs.present_perfect","D1-EN-B1-01-Q5":"english.grammar.verbs.present_perfect"},
    ("pi", "EN-B2-04"): {"D1-EN-B2-04-Q1":"english.grammar.verbs.modals","D1-EN-B2-04-Q2":"english.grammar.verbs.modal_perfect","D1-EN-B2-04-Q3":"english.grammar.verbs.modal_perfect","D1-EN-B2-04-Q4":"english.grammar.verbs.modal_perfect","D1-EN-B2-04-Q5":"english.grammar.verbs.modal_perfect"},
})
# R2C author micro-skill pilot: explicit task objective + worked key check.
# Evidence is bound to stem, given and key, and is not independent acceptance.
MICROSKILL_PILOT = {
  "D1-EN-A1-02-Q1": ["present_simple_third_person_singular","Sara is third-person singular; the habitual action takes goes","Every morning Sara ___ to school by bus.","[\"\",[\"go\",\"goes\",\"going\",\"is go\"]]","goes"],
  "D1-EN-A1-02-Q2": ["present_simple_plural_base_verb","Plural parents takes base drink in present simple","My parents ___ coffee in the morning.","[\"\",[\"drinks\",\"is drink\",\"drink\",\"drinking\"]]","drink"],
  "D1-EN-A1-02-Q3": ["present_simple_do_question_base_verb","Does carries agreement; main verb remains speak","Does he ___ English at home?","[\"\",[\"speak\",\"speaks\",\"speaking\",\"spoke\"]]","speak"],
  "D1-EN-A1-02-Q4": ["present_simple_singular_do_negation","Singular brother takes does not plus base like","My brother ___ not like spicy food.","[\"\",[\"do\",\"is\",\"does\",\"has\"]]","does"],
  "D1-EN-A1-02-Q5": ["present_simple_wh_question","Where asks location; does + Laura + base work","Laura works at a hospital. Which question correctly asks for her workplace?","[\"\",[\"Where Laura works?\",\"Where does Laura work?\",\"Where do Laura work?\",\"Where is Laura work?\"]]","Where does Laura work?"],
  "D1-EN-A1-03-Q1": ["indefinite_article_vowel_sound","Apple begins with a vowel sound; use an","I ate ___ apple after lunch.","[\"\",[\"a\",\"an\",\"the one\",\"any\"]]","an"],
  "D1-EN-A1-03-Q2": ["irregular_noun_plural","The irregular plural of child is children","One child is outside. Two ___ are inside.","[\"\",[\"childs\",\"childes\",\"children\",\"childrens\"]]","children"],
  "D1-EN-A1-03-Q3": ["demonstrative_plural_distance","Plural books over there takes those, not these","___ books over there are mine, not these books here.","[\"\",[\"This\",\"That\",\"Those\",\"A\"]]","Those"],
  "D1-EN-A1-03-Q4": ["indefinite_article_vowel_sound","Engineer begins with a vowel sound; singular occupation takes an","She is ___ engineer.","[\"\",[\"a\",\"an\",\"the one\",\"some\"]]","an"],
  "D1-EN-A1-03-Q5": ["definite_article_unique_referent","The sun is the uniquely identifiable referent","___ sun rises in the east.","[\"\",[\"A\",\"An\",\"The\",\"Some\"]]","The"],
  "D1-EN-A1-04-Q1": ["existential_there_singular_agreement","One book is singular; use there is","___ a book on the desk.","[\"\",[\"There are\",\"There is\",\"They is\",\"It have\"]]","There is"],
  "D1-EN-A1-04-Q2": ["existential_there_plural_agreement","Three chairs are plural; use there are","___ three chairs in this room.","[\"\",[\"There is\",\"It are\",\"There are\",\"There have\"]]","There are"],
  "D1-EN-A1-04-Q3": ["preposition_vertical_location","Below the table's surface in the given position corresponds to under","The cat is sleeping ___ the table, below its surface.","[\"\",[\"on\",\"under\",\"above\",\"between\"]]","under"],
  "D1-EN-A1-04-Q4": ["existential_there_plural_negation","Plural apples requires aren't; any is natural in a negative clause","There ___ any apples left in the basket.","[\"\",[\"isn't\",\"aren't\",\"don't\",\"doesn't\"]]","aren't"],
  "D1-EN-A1-04-Q5": ["existential_there_plural_agreement","Plural two windows agrees with there are","Choose the grammatically correct sentence.","[\"\",[\"There is two windows.\",\"There are a window.\",\"There are two windows.\",\"There be two windows.\"]]","There are two windows."],
  "D1-EN-A1-05-Q1": ["possessive_determiner_first_person_singular","My modifies notebook and denotes ownership by the speaker","This notebook belongs to me. It is ___ notebook.","[\"\",[\"my\",\"mine\",\"me\",\"I\"]]","my"],
  "D1-EN-A1-05-Q2": ["possessive_pronoun_third_person","His replaces Omar's shoes; no noun follows","Those shoes belong to Omar. They are ___.","[\"\",[\"he\",\"him\",\"his\",\"her\"]]","his"],
  "D1-EN-A1-05-Q3": ["modal_ability","Can expresses present ability to swim","She ___ swim very well.","[\"\",[\"cans\",\"can\",\"is can\",\"can to\"]]","can"],
  "D1-EN-A1-05-Q4": ["modal_question_inversion","Can precedes subject you; ride remains base form","Choose the correct question.","[\"\",[\"Can you ride a bicycle?\",\"You can ride a bicycle?\",\"Do can you ride a bicycle?\",\"Can ride you a bicycle?\"]]","Can you ride a bicycle?"],
  "D1-EN-A1-05-Q5": ["present_simple_plural_do_question","Plural parents takes auxiliary do before subject","___ your parents live nearby?","[\"\",[\"Does\",\"Are\",\"Do\",\"Is\"]]","Do"],
  "D1-EN-A2-01-Q1": ["present_simple_third_person_singular","Usually describes habitual action; Tom takes walks","Tom usually ___ to school, but today his father is driving him.","[\"\",[\"walk\",\"walks\",\"is walking\",\"walking\"]]","walks"],
  "D1-EN-A2-01-Q2": ["present_progressive_current_action","Right now indicates ongoing action; plural students takes are taking","Please be quiet! The students ___ an exam right now.","[\"\",[\"take\",\"takes\",\"are taking\",\"took\"]]","are taking"],
  "D1-EN-A2-01-Q3": ["present_progressive_current_action","Listen signals current action; singular baby takes is crying","Listen! A baby ___ next door.","[\"\",[\"cries\",\"is crying\",\"cry\",\"cried\"]]","is crying"],
  "D1-EN-A2-01-Q4": ["stative_verb_present_simple","Know expresses a current state rather than an ongoing dynamic action","Choose the standard sentence for the meaning 'I have this knowledge now'.","[\"\",[\"I am knowing the answer.\",\"I know the answer.\",\"I knows the answer.\",\"I knowing the answer.\"]]","I know the answer."],
  "D1-EN-A2-01-Q5": ["present_progressive_temporary_action","At this moment contrasts with normal routine; is working","Look at Nina on the video call right now. She normally works in the office, but she ___ from home at this moment.","[\"\",[\"work\",\"works\",\"is working\",\"has work\"]]","is working"],
  "D1-EN-A2-03-Q1": ["going_to_evidence_prediction","Visible black clouds provide present evidence for prediction","Look at those black storm clouds! It ___ soon.","[\"\",[\"is going to rain\",\"rained\",\"rains yesterday\",\"to rain\"]]","is going to rain"],
  "D1-EN-A2-03-Q2": ["will_spontaneous_decision","Ringing phone prompts a decision now; will answer","The phone is ringing. I ___ it!","[\"\",[\"answered\",\"am answering yesterday\",\"will answer\",\"answering\"]]","will answer"],
  "D1-EN-A2-03-Q3": ["going_to_prior_intention","A decision has already been made; are going to buy","They have decided to buy a new bicycle next month. They ___ one.","[\"\",[\"buying\",\"are going to buy\",\"bought\",\"have buy\"]]","are going to buy"],
  "D1-EN-A2-03-Q4": ["will_promise","Will expresses the speaker's promise about tomorrow","I promise I ___ you the notes tomorrow.","[\"\",[\"will send\",\"sent\",\"am send\",\"was sending\"]]","will send"],
  "D1-EN-A2-03-Q5": ["first_conditional_future_result","If + present simple press; future consequence will turn","If you press this button, the screen ___ on.","[\"\",[\"will turn\",\"turned\",\"turning\",\"have turned\"]]","will turn"],
  "D1-EN-A2-04-Q1": ["countable_quantifier_how_many","Apples are countable plural; ask how many","How ___ apples do you need?","[\"\",[\"much\",\"many\",\"little\",\"any of\"]]","many"],
  "D1-EN-A2-04-Q2": ["uncountable_quantifier_little","Milk is uncountable; very little signals insufficient quantity","There is very ___ milk left; we need to buy more.","[\"\",[\"few\",\"many\",\"little\",\"a few\"]]","little"],
  "D1-EN-A2-04-Q3": ["comparative_short_adjective","Big doubles final consonant before -er; bigger than","This room is ___ than that one.","[\"\",[\"biggest\",\"bigger\",\"most big\",\"as biger\"]]","bigger"],
  "D1-EN-A2-04-Q4": ["superlative_group_comparison","Comparison with all runners uses superlative fastest","Of all the runners, Mina was the ___.","[\"\",[\"faster\",\"fast\",\"fastest\",\"most fast\"]]","fastest"],
  "D1-EN-A2-04-Q5": ["countable_comparative_fewer","Edited English prefers fewer for plural count nouns","In standard edited English, choose the preferred form: This year there are ___ students in the class than last year.","[\"\",[\"less\",\"fewer\",\"little\",\"much\"]]","fewer"],
  "D1-EN-A2-05-Q1": ["modal_obligation","A red traffic light imposes obligation to stop","At a red traffic light, drivers ___ stop.","[\"\",[\"may\",\"must\",\"might\",\"can\"]]","must"],
  "D1-EN-A2-05-Q2": ["modal_advice","Should expresses advice based on exhaustion","You look exhausted. You ___ get some rest.","[\"\",[\"should\",\"can to\",\"mustn't\",\"may not\"]]","should"],
  "D1-EN-A2-05-Q3": ["modal_past_ability","Could describes ability at age four","When she was four years old, she ___ already count to twenty.","[\"\",[\"can\",\"could\",\"can to\",\"was can\"]]","could"],
  "D1-EN-A2-05-Q4": ["first_conditional_if_clause","Future condition uses present simple rains in if-clause","If it ___ tomorrow, we will stay at home.","[\"\",[\"will rain\",\"rained\",\"rains\",\"raining\"]]","rains"],
  "D1-EN-A2-05-Q5": ["causal_subordinator","Because introduces the finite clause explaining the reason","Choose a word that expresses the reason: We stayed inside ___ it was raining heavily.","[\"\",[\"although\",\"because\",\"unless\",\"but\"]]","because"],
  "D1-EN-B1-02-Q1": ["past_progressive_interrupted_action","Cooking was already underway when the phone rang","I was already at the stove preparing dinner. I ___ when the phone suddenly rang.","[\"\",[\"cooked\",\"was cooking\",\"am cooking\",\"have cooked\"]]","was cooking"],
  "D1-EN-B1-02-Q2": ["past_progressive_at_specific_time","An action in progress at 7 p.m. takes were playing","At exactly 7 p.m. yesterday, they were in the middle of a football game. They ___ football.","[\"\",[\"play\",\"played\",\"were playing\",\"have played\"]]","were playing"],
  "D1-EN-B1-02-Q3": ["past_simple_event_during_background","Met is the completed event during ongoing walking","While I was walking home, I ___ an old friend.","[\"\",[\"meet\",\"met\",\"was meeting\",\"have met\"]]","met"],
  "D1-EN-B1-02-Q4": ["past_progressive_interrupted_action","Sleeping is background action; rang is the interrupting event","Choose the correct sentence.","[\"\",[\"When the phone rang, she was sleeping.\",\"When the phone was ringing, she sleeping.\",\"When the phone rang, she were sleeping.\",\"When the phone rang, she has slept.\"]]","When the phone rang, she was sleeping."],
  "D1-EN-B1-02-Q5": ["past_progressive_interrupted_action","Studying was underway when lights went out; plural we takes were studying","We had started preparing for the exam and were still in the middle of it. The lights went out while we ___ for the exam.","[\"\",[\"study\",\"were studying\",\"studied yesterday\",\"have studied\"]]","were studying"],
  "D1-EN-B1-03-Q1": ["first_conditional_future_result","Standard future prediction after if + present uses will move","Choose the standard first-conditional prediction, not a habitual or scheduled action: If it rains tomorrow, we ___ the picnic indoors.","[\"\",[\"move\",\"moved\",\"will move\",\"would moved\"]]","will move"],
  "D1-EN-B1-03-Q2": ["second_conditional_hypothetical_result","Hypothetical present condition had more time takes would learn","If I had more free time, I ___ another language.","[\"\",[\"will learn\",\"would learn\",\"learned\",\"have learned\"]]","would learn"],
  "D1-EN-B1-03-Q3": ["unless_conditional_future_result","Unless means if not; failure is the predicted future consequence","Unless you study, you ___ the test.","[\"\",[\"would fail yesterday\",\"will fail\",\"failed yesterday\",\"failing\"]]","will fail"],
  "D1-EN-B1-03-Q4": ["second_conditional_were_subjunctive","Fixed hypothetical advice if I were you uses irrealis were","If I ___ you, I would check the instructions twice.","[\"\",[\"am\",\"was being\",\"were\",\"will be\"]]","were"],
  "D1-EN-B1-03-Q5": ["first_conditional_if_clause","If she practices is present simple third-person singular","If she ___ regularly, she will improve her vocabulary.","[\"\",[\"practice\",\"practices\",\"will practice\",\"practiced\"]]","practices"],
  "D1-EN-B1-04-Q1": ["relative_person_subject","Who refers to teacher and is subject of helped","The teacher ___ helped us yesterday is very patient.","[\"\",[\"which\",\"who\",\"where\",\"whose\"]]","who"],
  "D1-EN-B1-04-Q2": ["relative_thing_object","Which refers to book, object of borrowed, among options","This is the book ___ I borrowed from the library.","[\"\",[\"where\",\"whose\",\"which\",\"who\"]]","which"],
  "D1-EN-B1-04-Q3": ["past_passive_singular_agreement","Bridge receives action in 2010; was plus built","The bridge ___ in 2010.","[\"\",[\"built\",\"was built\",\"is build\",\"has build\"]]","was built"],
  "D1-EN-B1-04-Q4": ["present_passive_singular_agreement","English is singular and receives action; is spoken","English ___ in many countries.","[\"\",[\"speaks\",\"is spoken\",\"spoke\",\"is speaking by\"]]","is spoken"],
  "D1-EN-B1-04-Q5": ["past_passive_plural_agreement","Letters plural; completed passive event uses were sent","Choose the correct sentence.","[\"\",[\"The letters were sent yesterday.\",\"The letters was sent yesterday.\",\"The letters were send yesterday.\",\"The letters sent by yesterday.\"]]","The letters were sent yesterday."],
  "D1-EN-B1-05-Q1": ["reported_be_standard_backshift","Explicit standard backshift changes am to was for she","Yesterday Anna said, 'I am tired.' Use standard tense backshift in the later report: Anna said she ___ tired.","[\"\",[\"is\",\"was\",\"be\",\"has\"]]","was"],
  "D1-EN-B1-05-Q2": ["reported_speech_tell_object","Tell takes recipient me before that-clause","He ___ me that the meeting was canceled.","[\"\",[\"said\",\"told\",\"spoke\",\"talked\"]]","told"],
  "D1-EN-B1-05-Q3": ["gerund_after_enjoy","Enjoy selects gerund reading","She enjoys ___ books on weekends.","[\"\",[\"read\",\"to read\",\"reading\",\"reads\"]]","reading"],
  "D1-EN-B1-05-Q4": ["to_infinitive_after_decide","Decide selects to-infinitive to leave","They decided ___ early to avoid traffic.","[\"\",[\"leave\",\"leaving\",\"to leave\",\"left\"]]","to leave"],
  "D1-EN-B1-05-Q5": ["reported_yes_no_question","Whether introduces reported yes/no question with statement order","He asked me ___ I was ready for the exam.","[\"\",[\"that\",\"whether\",\"what\",\"whose\"]]","whether"],
  "D1-EN-B2-01-Q1": ["past_perfect_prior_event","Train departure precedes past arrival; had left","By the time I arrived at the station, the train ___.","[\"\",[\"leaves\",\"has left\",\"had left\",\"will leave\"]]","had left"],
  "D1-EN-B2-01-Q2": ["future_perfect_completion_deadline","By next Friday sets completion deadline in future; will have completed","By next Friday, she ___ the entire project.","[\"\",[\"will have completed\",\"has completed yesterday\",\"had completed\",\"completing\"]]","will have completed"],
  "D1-EN-B2-01-Q3": ["past_perfect_progressive_duration","Two hours of ongoing waiting precede past arrival","They ___ for two hours when the bus finally arrived.","[\"\",[\"are waiting\",\"had been waiting\",\"have waited tomorrow\",\"will be waiting\"]]","had been waiting"],
  "D1-EN-B2-01-Q4": ["past_perfect_prior_event","Internships completed before graduation in 2020","By the time she graduated in 2020, she ___ two internships.","[\"\",[\"completes\",\"will complete\",\"had completed\",\"is completing\"]]","had completed"],
  "D1-EN-B2-01-Q5": ["past_perfect_prior_event","Leaving keys precedes past realization on arriving home","When I got home last night, I realized I ___ my keys at the office.","[\"\",[\"had left\",\"leave\",\"will leave\",\"am leaving\"]]","had left"],
  "D1-EN-B2-02-Q1": ["third_conditional_counterfactual_past_result","Had studied condition concerns past; would have passed unreal result","If she had studied harder, she ___ the exam last week.","[\"\",[\"would pass\",\"will have passed\",\"would have passed\",\"had passed\"]]","would have passed"],
  "D1-EN-B2-02-Q2": ["third_conditional_counterfactual_past_result","Had known is unreal past condition; would have called past result","If I had known about the delay yesterday, I ___ you immediately.","[\"\",[\"will call\",\"would call\",\"would have called\",\"had called\"]]","would have called"],
  "D1-EN-B2-02-Q3": ["mixed_conditional_past_cause_present_result","Earlier bedtime would affect tiredness now","If I had gone to bed earlier last night, I ___ so tired now.","[\"\",[\"wouldn't be\",\"wouldn't have been yesterday\",\"won't be yesterday\",\"am not\"]]","wouldn't be"],
  "D1-EN-B2-02-Q4": ["mixed_conditional_present_trait_past_result","General present trait would change yesterday's past outcome","If he were more careful generally, he ___ that vase yesterday.","[\"\",[\"won't break\",\"wouldn't have broken\",\"hadn't broken\",\"doesn't break\"]]","wouldn't have broken"],
  "D1-EN-B2-02-Q5": ["mixed_conditional_past_cause_present_result","Past study would affect present comprehension","If they had studied English for years, they ___ this article easily now.","[\"\",[\"would have understood yesterday\",\"will understand yesterday\",\"would understand\",\"had understood\"]]","would understand"],
  "D1-EN-B2-03-Q1": ["causative_have_object_past_participle","A professional performed service; have + object + past participle","I ___ at a salon yesterday; a professional did it for me.","[\"\",[\"cutting my hair\",\"had my hair cut\",\"have cut my hair tomorrow\",\"was my hair cutting\"]]","had my hair cut"],
  "D1-EN-B2-03-Q2": ["past_passive_singular_agreement","Report received approval yesterday; was approved","The report ___ by the committee yesterday afternoon.","[\"\",[\"was approved\",\"has approve\",\"is approving\",\"was approve\"]]","was approved"],
  "D1-EN-B2-03-Q3": ["causative_get_object_past_participle","Mechanic did repair; get + object + past participle","Last week, Clara ___ by a mechanic after her car broke down.","[\"\",[\"got her car repaired\",\"got her car repair\",\"had repaired her car by herself\",\"was got her car repair\"]]","got her car repaired"],
  "D1-EN-B2-03-Q4": ["passive_make_to_infinitive","Passive was made requires to apologize, unlike active make + bare verb","He was made ___ publicly for his mistake.","[\"\",[\"apologize\",\"apologizing\",\"to apologize\",\"apologized\"]]","to apologize"],
  "D1-EN-B2-03-Q5": ["present_progressive_passive","Bridge receives action in progress now; is being repaired","The old bridge ___ right now, so drivers must use the detour.","[\"\",[\"repairs\",\"is being repaired\",\"has been repair\",\"was repairing\"]]","is being repaired"],
  "D1-EN-B2-05-Q1": ["concessive_subordinator_finite_clause","Although introduces finite clause it was raining","___ it was raining heavily, the team continued playing.","[\"\",[\"Although\",\"Despite\",\"In spite\",\"However\"]]","Although"],
  "D1-EN-B2-05-Q2": ["despite_noun_phrase_concession","Despite takes noun phrase the heavy rain","___ the heavy rain, the match continued.","[\"\",[\"Although\",\"Even though\",\"Despite\",\"Whereas\"]]","Despite"],
  "D1-EN-B2-05-Q3": ["not_only_fronted_do_inversion","Fronted not only triggers did before he; base finish follows","Not only ___ finish early, but he also helped his classmates.","[\"\",[\"he did\",\"did he\",\"he has\",\"he does\"]]","did he"],
  "D1-EN-B2-05-Q4": ["hardly_past_perfect_inversion","Fronted hardly triggers had before we; arrived follows","Hardly ___ we arrived when the lights went out.","[\"\",[\"had\",\"have\",\"will\",\"are\"]]","had"],
  "D1-EN-B2-05-Q5": ["it_cleft_person_focus","It was Maria who identifies focused person as subject of solved","It was Maria ___ solved the puzzle, not the other students.","[\"\",[\"whom\",\"whose\",\"who\",\"which\"]]","who"],
  "D1-ALG-01-Q1": ["solve_two_step_linear","3x=15, x=5","Solve: 3x + 7 = 22.","[\"\",[\"4\",\"5\",\"7\",\"9\"]]","5"],
  "D1-ALG-01-Q2": ["solve_factored_linear","x−2=5, x=7","Solve: 4(x − 2) = 20.","[\"\",[\"5\",\"7\",\"8\",\"10\"]]","7"],
  "D1-ALG-01-Q3": ["solve_linear_both_sides","3x=12, x=4","Solve: 5x + 8 = 2x + 20.","[\"\",[\"2\",\"3\",\"4\",\"6\"]]","4"],
  "D1-ALG-01-Q4": ["recognize_inconsistent_equation","2x+6=2x+7 reduces to false 6=7","How many solutions does 2(x + 3) = 2x + 7 have?","[\"\",[\"Exactly one: x = 1\",\"Exactly one: x = 7\",\"Infinitely many solutions\",\"No solution\"]]","No solution"],
  "D1-ALG-01-Q5": ["model_fixed_plus_rate","12+3m=39; m=9","A taxi charges $12 as a fixed fee and $3 per mile. The total fare is $39. How many miles were traveled?","[\"\",[\"7\",\"8\",\"9\",\"13\"]]","9"],
  "D1-EN-A1-01-Q1": ["be_present_first_person_singular","Subject I takes am","I ___ ready for class.","[\"\",[\"is\",\"am\",\"are\",\"be\"]]","am"],
  "D1-EN-A1-01-Q2": ["be_present_plural_agreement","Plural friends takes are","My friends ___ in the library now.","[\"\",[\"are\",\"is\",\"am\",\"be\"]]","are"],
  "D1-EN-A1-01-Q3": ["be_present_singular_negation","Singular this answer takes is not, contracted isn't","This answer ___ correct; the calculation has an error.","[\"\",[\"isn't\",\"aren't\",\"don't\",\"not\"]]","isn't"],
  "D1-EN-A1-01-Q4": ["be_question_singular_inversion","Singular problem takes is before subject in yes/no question","___ the problem difficult?","[\"\",[\"Do\",\"Are\",\"Is\",\"Am\"]]","Is"],
  "D1-EN-A1-01-Q5": ["be_present_plural_agreement","My sister and I form plural subject requiring are","My sister and I ___ ready for the exam.","[\"\",[\"am\",\"is\",\"are\",\"be\"]]","are"],
  "D1-EN-A2-02-Q1": ["past_simple_irregular_go","Yesterday is finished past; go has irregular past went","Yesterday we ___ to the museum.","[\"\",[\"go\",\"went\",\"gone\",\"going\"]]","went"],
  "D1-EN-A2-02-Q2": ["past_simple_did_question_base_verb","Did carries tense; main verb remains send","Did Maya ___ the message?","[\"\",[\"sent\",\"send\",\"sends\",\"sending\"]]","send"],
  "D1-EN-A2-02-Q3": ["past_simple_did_negation_base_verb","Last weekend takes didn't plus base visit","We ___ visit our grandparents last weekend because they were away.","[\"\",[\"didn't\",\"weren't\",\"doesn't\",\"aren't\"]]","didn't"],
  "D1-EN-A2-02-Q4": ["past_simple_finished_time","Two hours ago signals completed past; finished","I ___ the assignment two hours ago.","[\"\",[\"finish\",\"have finished\",\"finished\",\"finishes\"]]","finished"],
  "D1-EN-A2-02-Q5": ["past_simple_affirmative_negative_contrast","Last summer uses rented and didn't + base stay","Last summer they ___ a small house, but they ___ there for long.","[\"\",[\"rented / didn't stay\",\"rent / don't stay\",\"have rented / haven't stayed\",\"renting / not stayed\"]]","rented / didn't stay"],
  "D1-EN-B1-01-Q1": ["present_perfect_experience_so_far","So far indicates experience up to now; have seen","I ___ that film three times so far.","[\"\",[\"saw\",\"have seen\",\"was seeing\",\"see\"]]","have seen"],
  "D1-EN-B1-01-Q2": ["past_simple_finished_time","Specified finished year 2024 takes past traveled","We ___ to Astana in 2024.","[\"\",[\"have traveled\",\"travel\",\"traveled\",\"had traveled\"]]","traveled"],
  "D1-EN-B1-01-Q3": ["present_perfect_continuing_since","Since 2022 plus continuing employment takes has worked","She ___ here since 2022 and still enjoys her job.","[\"\",[\"worked\",\"has worked\",\"works\",\"had worked\"]]","has worked"],
  "D1-EN-B1-01-Q4": ["present_perfect_experience_participle","Have you ever requires past participle eaten","Have you ever ___ sushi?","[\"\",[\"eat\",\"ate\",\"eaten\",\"eating\"]]","eaten"],
  "D1-EN-B1-01-Q5": ["duration_preposition_for","Five years is duration; for","We have lived in this city ___ five years.","[\"\",[\"since\",\"during\",\"for\",\"from\"]]","for"],
  "D1-EN-B2-04-Q1": ["modal_present_negative_deduction","Physical presence in Almaty rules out simultaneous presence in Paris","Alex is sitting next to me in Almaty right now. He ___ be in Paris right now.","[\"\",[\"can't\",\"must\",\"might\",\"should\"]]","can't"],
  "D1-EN-B2-04-Q2": ["modal_perfect_past_deduction","Excellent results and months of study support strong past deduction must have prepared","The exam results are excellent; after months of studying, Mira ___ prepared very thoroughly.","[\"\",[\"can't have\",\"must have\",\"must\",\"shouldn't have\"]]","must have"],
  "D1-EN-B2-04-Q3": ["modal_perfect_past_regret","Ignored instructions caused failure; should have expresses missed past advice","I failed the quiz because I ignored the instructions. I ___ read them more carefully.","[\"\",[\"must have\",\"should have\",\"can have\",\"may\"]]","should have"],
  "D1-EN-B2-04-Q4": ["modal_perfect_past_possibility","Cause uncertain; might have expresses possible past action","I don't know why the lights are on. Someone ___ have left them on by accident.","[\"\",[\"must\",\"might\",\"can't\",\"should\"]]","might"],
  "D1-EN-B2-04-Q5": ["modal_perfect_negative_deduction","Simultaneous observed presence rules out the other departure; can't have been","I saw Sam physically in our office at exactly 10 a.m., so he ___ have been on a flight departing from another city at the same moment.","[\"\",[\"must\",\"might\",\"can't\",\"should\"]]","can't"],
  "D1-ADV-01-Q1": ["distribute_single_factor","3 multiplies both x and 4","Which expression is equivalent to 3(x + 4)?","[\"\",[\"3x + 4\",\"3x + 12\",\"x + 12\",\"12x\"]]","3x + 12"],
  "D1-ADV-01-Q2": ["expand_binomial_product","x²+3x+2x+6=x²+5x+6","Expand (x + 2)(x + 3).","[\"\",[\"x² + 6\",\"x² + 5x + 6\",\"x² + 6x + 5\",\"2x + 5\"]]","x² + 5x + 6"],
  "D1-ADV-01-Q3": ["collect_like_terms","2x+4x=6x","Simplify 2x + 4x − 5.","[\"\",[\"6x − 5\",\"6x + 5\",\"8x − 5\",\"6x\"]]","6x − 5"],
  "D1-ADV-01-Q4": ["distribute_negative_sign","−2x+3+x=−x+3","Simplify −(2x − 3) + x.","[\"\",[\"3x − 3\",\"−3x + 3\",\"−x + 3\",\"−x − 3\"]]","−x + 3"],
  "D1-ADV-01-Q5": ["construct_rectangle_perimeter","2(7+x)=14+2x","A rectangle has length 7 and width x. Which expression represents its perimeter?","[\"\",[\"7x\",\"14 + 2x\",\"7 + x\",\"14x\"]]","14 + 2x"],
  "D1-ADV-02-Q1": ["solve_square_equation","x=±√9=±3","What are all real solutions of x² = 9?","[\"\",[\"3 only\",\"−3 only\",\"−3 and 3\",\"9 only\"]]","−3 and 3"],
  "D1-ADV-02-Q2": ["factor_quadratic_integer_roots","(x−2)(x−3)=0","Solve x² − 5x + 6 = 0.","[\"\",[\"−2, −3\",\"1, 6\",\"2, 3\",\"−1, −6\"]]","2, 3"],
  "D1-ADV-02-Q3": ["read_quadratic_vertex","Vertex form gives (4,1)","What is the vertex of y = (x − 4)² + 1?","[\"\",[\"(−4,1)\",\"(4,1)\",\"(1,4)\",\"(4,−1)\"]]","(4,1)"],
  "D1-ADV-02-Q4": ["discriminant_negative_no_real_roots","D=4−20=−16","How many real roots does x² + 2x + 5 = 0 have?","[\"\",[\"0\",\"1\",\"2\",\"Infinitely many\"]]","0"],
  "D1-ADV-02-Q5": ["quadratic_vertex_time","−20/(2×−5)=2, within t≥0","A toy's height is h(t) = −5t² + 20t + 1, for t≥0. At what time does it reach maximum height?","[\"\",[\"1 second\",\"2 seconds\",\"4 seconds\",\"5 seconds\"]]","2 seconds"],
  "D1-ADV-03-Q1": ["polynomial_degree_highest_exponent","Highest nonzero power is 4","What is the degree of p(x) = 3x⁴ − 2x + 1?","[\"\",[\"1\",\"2\",\"3\",\"4\"]]","4"],
  "D1-ADV-03-Q2": ["factor_theorem_evaluate_root","Factor x−2 implies p(2)=0","If (x − 2) is a factor of p(x), what must be true?","[\"\",[\"p(0)=2\",\"p(2)=0\",\"p(−2)=0\",\"p(2)=2\"]]","p(2)=0"],
  "D1-ADV-03-Q3": ["evaluate_polynomial_at_input","2³−4×2=0","Evaluate p(2) for p(x)=x³−4x.","[\"\",[\"−8\",\"0\",\"4\",\"8\"]]","0"],
  "D1-ADV-03-Q4": ["polynomial_end_behavior","Leading term −2x³ dominates as x tends to positive infinity","For p(x)=−2x³+x, what happens to p(x) as x approaches positive infinity?","[\"\",[\"It approaches positive infinity\",\"It approaches negative infinity\",\"It approaches 0\",\"It stays equal to −2\"]]","It approaches negative infinity"],
  "D1-ADV-03-Q5": ["evaluate_polynomial_at_input","4(20−4)=64","Revenue from x items is R(x)=x(20−x). What is R(4)?","[\"\",[\"16\",\"40\",\"64\",\"80\"]]","64"],
  "D1-ADV-04-Q1": ["evaluate_exponential_function","3×2²=12","For f(x)=3·2ˣ, what is f(2)?","[\"\",[\"6\",\"9\",\"12\",\"24\"]]","12"],
  "D1-ADV-04-Q2": ["construct_exponential_growth_model","Initial 100, multiplier 1.05 each year","A $100 investment grows by 5% each year. Which model gives its value after t years?","[\"\",[\"100 + 5t\",\"100(0.95)ᵗ\",\"100(1.05)ᵗ\",\"5(100)ᵗ\"]]","100(1.05)ᵗ"],
  "D1-ADV-04-Q3": ["solve_exponential_common_base","16=2⁴","Solve 2ˣ = 16.","[\"\",[\"2\",\"3\",\"4\",\"8\"]]","4"],
  "D1-ADV-04-Q4": ["compound_decay_multiple_periods","80×(1/2)³=10","A quantity starts at 80 and halves every hour. How much remains after 3 hours?","[\"\",[\"5\",\"10\",\"20\",\"40\"]]","10"],
  "D1-ADV-04-Q5": ["compound_growth_multiple_periods","7×2³=56","A bacteria culture starts with 7 cells and doubles each day. How many cells are there after 3 days?","[\"\",[\"21\",\"28\",\"42\",\"56\"]]","56"],
  "D1-ADV-05-Q1": ["rational_domain_excluded_value","Denominator vanishes at x=2","For which real x is x/(x−2) undefined?","[\"\",[\"−2\",\"0\",\"1\",\"2\"]]","2"],
  "D1-ADV-05-Q2": ["cancel_common_factor_preserve_domain","Factor (x−3)(x+3), cancel for x≠3","For x≠3, simplify (x²−9)/(x−3).","[\"\",[\"x−3\",\"x+3\",\"x²+3\",\"1\"]]","x+3"],
  "D1-ADV-05-Q3": ["solve_rational_equation_isolate_reciprocal","Nonzero x and equal reciprocals imply x=4","Solve 1/x = 1/4.","[\"\",[\"−4\",\"1/4\",\"4\",\"0\"]]","4"],
  "D1-ADV-05-Q4": ["solve_rational_equation_cross_multiply","x+1=2x−2; x=3≠1","Solve (x+1)/(x−1)=2.","[\"\",[\"1\",\"2\",\"3\",\"−3\"]]","3"],
  "D1-ADV-05-Q5": ["combine_equal_work_rates","Each rate 1/t; combined rate 2/t; time t/2","One machine completes a task in t hours. If two identical machines work at the same constant rate simultaneously, how long do they take together?","[\"\",[\"2t hours\",\"t hours\",\"t/2 hours\",\"t² hours\"]]","t/2 hours"],
  "D1-ADV-06-Q1": ["principal_square_root","Nonnegative root of 49 is 7","What is the principal square root of 49?","[\"\",[\"−7\",\"7\",\"±7\",\"14\"]]","7"],
  "D1-ADV-06-Q2": ["solve_isolated_radical_constant","x+1=16; x=15","Solve √(x+1) = 4.","[\"\",[\"3\",\"8\",\"15\",\"17\"]]","15"],
  "D1-ADV-06-Q3": ["solve_isolated_radical_constant","3x+1=25; x=8","Solve √(3x+1)=5.","[\"\",[\"6\",\"8\",\"9\",\"12\"]]","8"],
  "D1-ADV-06-Q4": ["square_root_square_absolute_value","Principal square root of x² is nonnegative magnitude of x","Which expression equals √(x²) for every real x?","[\"\",[\"x\",\"−x\",\"|x|\",\"x²\"]]","|x|"],
  "D1-ADV-06-Q5": ["simplify_square_root_factor","Side √72=√(36×2)=6√2","A square has area 72 square units. What is its exact positive side length?","[\"\",[\"6√2\",\"12√2\",\"36\",\"72\"]]","6√2"],
  "D1-ADV-07-Q1": ["absolute_value_magnitude","Distance of −7 from zero is 7","What is |−7|?","[\"\",[\"−7\",\"0\",\"7\",\"14\"]]","7"],
  "D1-ADV-07-Q2": ["solve_absolute_value_two_branches","x=±5","What are all real solutions of |x|=5?","[\"\",[\"5 only\",\"−5 only\",\"−5 and 5\",\"0 and 5\"]]","−5 and 5"],
  "D1-ADV-07-Q3": ["solve_absolute_value_two_branches","x−2=±3; x=−1 or 5","Solve |x−2|=3.","[\"\",[\"−1 and 5\",\"1 and 5\",\"−3 and 3\",\"2 and 3\"]]","−1 and 5"],
  "D1-ADV-07-Q4": ["absolute_value_negative_rhs_impossible","Absolute value cannot equal −2","How many real solutions does |x+1|=−2 have?","[\"\",[\"0\",\"1\",\"2\",\"Infinitely many\"]]","0"],
  "D1-ADV-07-Q5": ["absolute_value_distance_model","4±7 gives −3 and 11","On a number line, which points are 7 units away from 4?","[\"\",[\"−7 and 7\",\"−3 and 11\",\"3 and 11\",\"−11 and 3\"]]","−3 and 11"],
  "D1-ADV-08-Q1": ["recognize_quadratic_graph_shape","y=x² is a parabola","What kind of graph does y=x² have?","[\"\",[\"Straight line\",\"Parabola\",\"Circle\",\"Horizontal line\"]]","Parabola"],
  "D1-ADV-08-Q2": ["evaluate_quadratic_function","(−2)²+3=7","For f(x)=x²+3, find f(−2).","[\"\",[\"−1\",\"1\",\"5\",\"7\"]]","7"],
  "D1-ADV-08-Q3": ["recognize_nonlinear_polynomial","Cubic y=x³ is nonlinear","Which function is nonlinear?","[\"\",[\"y=4x−2\",\"y=5\",\"y=x³\",\"y=−x\"]]","y=x³"],
  "D1-ADV-08-Q4": ["quadratic_x_intercepts","x²−4=0 gives x=±2","What are the x-intercepts of y=x²−4?","[\"\",[\"−4 and 4\",\"−2 and 2\",\"0 and 4\",\"2 only\"]]","−2 and 2"],
  "D1-ADV-08-Q5": ["evaluate_square_area_expression","Side 3+1=4 cm, area 16 cm²","A square's side is (x+1) cm. When x=3, what is its area?","[\"\",[\"4 cm²\",\"8 cm²\",\"12 cm²\",\"16 cm²\"]]","16 cm²"],
  "D1-ADV-09-Q1": ["intersect_parabola_horizontal","x²=4 implies x=±2","For y=x² and y=4, what x-values occur at intersections?","[\"\",[\"0 only\",\"2 only\",\"−2 and 2\",\"−4 and 4\"]]","−2 and 2"],
  "D1-ADV-09-Q2": ["intersect_line_parabola_points","x²−x−2=0 gives x=−1,2; y=1,4","Which intersection points solve y=x² and y=x+2?","[\"\",[\"(−1,1) and (2,4)\",\"(1,1) and (2,4)\",\"(−2,4) and (1,1)\",\"(0,0) and (2,4)\"]]","(−1,1) and (2,4)"],
  "D1-ADV-09-Q3": ["intersect_parabola_horizontal_count","x²≥0 cannot equal −1","How many real intersections do y=x² and y=−1 have?","[\"\",[\"0\",\"1\",\"2\",\"Infinitely many\"]]","0"],
  "D1-ADV-09-Q4": ["tangent_discriminant_zero","x²−2x+1=(x−1)²=0 has one root","How many intersections do y=x² and y=2x−1 have?","[\"\",[\"0\",\"1\",\"2\",\"3\"]]","1"],
  "D1-ADV-09-Q5": ["intersect_line_parabola_roots","x²−2x−3=(x−3)(x+1)=0","The system y=2x+3 and y=x² has which x-coordinates of intersections?","[\"\",[\"−3 and 1\",\"−1 and 3\",\"1 and 3\",\"−3 and −1\"]]","−1 and 3"],
  "D1-ALG-02-Q1": ["check_point_on_line","2×2+5=9","Which point satisfies the equation 2x + y = 9?","[\"\",[\"(2, 4)\",\"(2, 5)\",\"(3, 4)\",\"(1, 6)\"]]","(2, 5)"],
  "D1-ALG-02-Q2": ["evaluate_linear_function","3×4−2=10","If y = 3x − 2, what is y when x = 4?","[\"\",[\"8\",\"10\",\"12\",\"14\"]]","10"],
  "D1-ALG-02-Q3": ["construct_line_from_two_points","m=(7−3)/(3−1)=2; b=3−2=1","A line passes through (1, 3) and (3, 7). Which equation describes it?","[\"\",[\"y = x + 2\",\"y = 3x\",\"y = 2x + 1\",\"y = 2x − 1\"]]","y = 2x + 1"],
  "D1-ALG-02-Q4": ["convert_standard_to_slope_intercept","−3y=12−2x gives y=(2/3)x−4","Which is an equivalent form of 2x − 3y = 12?","[\"\",[\"y = (2/3)x + 4\",\"y = −(2/3)x − 4\",\"y = (2/3)x − 4\",\"y = 2x − 4\"]]","y = (2/3)x − 4"],
  "D1-ALG-02-Q5": ["evaluate_fixed_plus_rate","12+5×9=57","A club charges a $12 registration fee and $5 per visit. Its total cost is y = 12 + 5x. What is y for 9 visits?","[\"\",[\"45\",\"52\",\"57\",\"108\"]]","57"],
  "D1-ALG-03-Q1": ["slope_from_two_points","(13−5)/(6−2)=2","What is the slope of the line through (2, 5) and (6, 13)?","[\"\",[\"1\",\"2\",\"4\",\"8\"]]","2"],
  "D1-ALG-03-Q2": ["read_initial_value","At x=0, y=7","What is the y-intercept of y = −3x + 7?","[\"\",[\"−3\",\"0\",\"3\",\"7\"]]","7"],
  "D1-ALG-03-Q3": ["evaluate_linear_function","4×(−2)+1=−7","For f(x) = 4x + 1, what is f(−2)?","[\"\",[\"−9\",\"−7\",\"7\",\"9\"]]","−7"],
  "D1-ALG-03-Q4": ["classify_parallel_distinct","Equal slopes 2, different intercepts","How are the graphs of y = 2x + 1 and y = 2x − 4 related?","[\"\",[\"They intersect at one point\",\"They are the same line\",\"They are parallel distinct lines\",\"They are perpendicular\"]]","They are parallel distinct lines"],
  "D1-ALG-03-Q5": ["construct_linear_model","Fixed 10 plus 4 per class","A gym charges $10 once plus $4 per class. Which function gives the cost C(n) after n classes?","[\"\",[\"C(n)=14n\",\"C(n)=10n+4\",\"C(n)=10+4n\",\"C(n)=4+10/n\"]]","C(n)=10+4n"],
  "D1-ALG-04-Q1": ["solve_elimination_pair","Add equations: 2x=10, x=5; y=3","Solve x + y = 8 and x − y = 2.","[\"\",[\"(3,5)\",\"(4,4)\",\"(5,3)\",\"(6,2)\"]]","(5,3)"],
  "D1-ALG-04-Q2": ["solve_substitution_pair","x+2x=12, x=4; y=8","Solve y = 2x and x + y = 12.","[\"\",[\"(3,6)\",\"(4,8)\",\"(6,12)\",\"(8,4)\"]]","(4,8)"],
  "D1-ALG-04-Q3": ["solve_elimination_add","Add: 4x=12, x=3","The system is 3x + y = 11 and x − y = 1. What is x?","[\"\",[\"2\",\"3\",\"4\",\"5\"]]","3"],
  "D1-ALG-04-Q4": ["classify_parallel_no_solution","Same slope, distinct intercepts, no intersection","How many solutions does the system y = 2x + 1 and y = 2x − 4 have?","[\"\",[\"No solutions\",\"Exactly one\",\"Exactly two\",\"Infinitely many\"]]","No solutions"],
  "D1-ALG-04-Q5": ["model_two_quantity_revenue","8a+5(13−a)=83; 3a=18; a=6","A theater sold 13 tickets: adult tickets cost $8, child tickets $5, and total receipts were $83. How many adult tickets were sold?","[\"\",[\"4\",\"5\",\"6\",\"7\"]]","6"],
  "D1-ALG-05-Q1": ["positive_coefficient_inequality","3x<9 implies x<3","Solve 3x + 2 < 11.","[\"\",[\"x < 3\",\"x > 3\",\"x < 9\",\"x > 9\"]]","x < 3"],
  "D1-ALG-05-Q2": ["negative_coefficient_inequality","Divide by −2 and reverse, x≤−4","Solve −2x ≥ 8.","[\"\",[\"x ≥ −4\",\"x ≤ −4\",\"x ≥ 4\",\"x ≤ 4\"]]","x ≤ −4"],
  "D1-ALG-05-Q3": ["convert_strict_inequality_interval","Values above 2 exclude 2 and extend without upper bound","Which interval represents x > 2?","[\"\",[\"[2, ∞)\",\"(−∞, 2)\",\"(2, ∞)\",\"(−∞, 2]\"]]","(2, ∞)"],
  "D1-ALG-05-Q4": ["negative_coefficient_inequality","−3x<−6 gives x>2","Solve 5 − 3x < −1.","[\"\",[\"x < 2\",\"x > 2\",\"x < −2\",\"x > −2\"]]","x > 2"],
  "D1-ALG-05-Q5": ["maximize_integer_budget","15+6n≤57 gives n≤7","A ticket service adds a $15 fixed fee to $6 per ticket. If the budget is at most $57, what is the maximum number of tickets?","[\"\",[\"6\",\"7\",\"8\",\"9\"]]","7"],
  "D1-PSD-01-Q1": ["part_to_part_ratio","Three red to five green gives 3:5","A basket contains 3 red apples and 5 green apples. What is the ratio of red to green apples?","[\"\",[\"3:5\",\"5:3\",\"3:8\",\"8:5\"]]","3:5"],
  "D1-PSD-01-Q2": ["compute_speed","240/4=60 km/h","A car travels 240 kilometers in 4 hours at a constant speed. What is its speed?","[\"\",[\"40 km/h\",\"50 km/h\",\"60 km/h\",\"960 km/h\"]]","60 km/h"],
  "D1-PSD-01-Q3": ["scale_part_to_part_ratio","8/2=4; white 3×4=12 liters","Paint is mixed with blue and white in the ratio 2:3. If blue paint is 8 liters, how much white paint is needed?","[\"\",[\"3 liters\",\"8 liters\",\"12 liters\",\"24 liters\"]]","12 liters"],
  "D1-PSD-01-Q4": ["convert_length_units","2.5×1000=2500 meters","How many meters are in 2.5 kilometers?","[\"\",[\"25\",\"250\",\"2500\",\"25000\"]]","2500"],
  "D1-PSD-01-Q5": ["scale_proportional_quantity","9/3=3; rice 2×3=6 cups","A recipe uses 2 cups of rice for 3 servings. How many cups are needed for 9 servings at the same ratio?","[\"\",[\"3\",\"4\",\"6\",\"9\"]]","6"],
  "D1-PSD-02-Q1": ["calculate_percent_of_quantity","0.25×80=20","What is 25% of 80?","[\"\",[\"10\",\"20\",\"25\",\"40\"]]","20"],
  "D1-PSD-02-Q2": ["apply_percent_increase","50×1.1=55","Increase 50 by 10%. What is the new value?","[\"\",[\"51\",\"55\",\"60\",\"65\"]]","55"],
  "D1-PSD-02-Q3": ["apply_percent_discount","120×0.75=90","A $120 jacket is discounted by 25%. What is the sale price?","[\"\",[\"$30\",\"$75\",\"$90\",\"$95\"]]","$90"],
  "D1-PSD-02-Q4": ["compound_opposite_percentage_changes","100×1.2×0.8=96","A price rises 20% and then falls 20%. Starting from $100, what is the final price?","[\"\",[\"$80\",\"$96\",\"$100\",\"$104\"]]","$96"],
  "D1-PSD-02-Q5": ["reverse_percent_discount","45/0.9=50","An item costs $45 after a 10% discount. What was the original price?","[\"\",[\"$40.50\",\"$49.50\",\"$50\",\"$55\"]]","$50"],
  "D1-PSD-03-Q1": ["calculate_median_odd","Ordered middle value 3","What is the median of the values 1, 3, 5?","[\"\",[\"1\",\"3\",\"4\",\"5\"]]","3"],
  "D1-PSD-03-Q2": ["calculate_arithmetic_mean","(2+4+8+10)/4=6","Find the mean of 2, 4, 8, 10.","[\"\",[\"4\",\"5\",\"6\",\"8\"]]","6"],
  "D1-PSD-03-Q3": ["calculate_range","14−4=10","Find the range of 4, 7, 10, 14.","[\"\",[\"7\",\"10\",\"11\",\"14\"]]","10"],
  "D1-PSD-03-Q4": ["median_outlier_resistance","Median is rank-based, less sensitive to extreme magnitude","Which summary is generally more resistant to a single extremely large outlier?","[\"\",[\"Mean\",\"Median\",\"Maximum\",\"Range\"]]","Median"],
  "D1-PSD-03-Q5": ["weighted_combined_mean","(3×10+2×20)/5=14","Three students scored 10 points each and two students scored 20 points each. What is their mean score?","[\"\",[\"12\",\"14\",\"15\",\"16\"]]","14"],
  "D1-PSD-04-Q1": ["identify_positive_association","Both variables tend to increase together","In a scatterplot, points tend to rise from left to right. What association does this suggest?","[\"\",[\"Positive\",\"Negative\",\"No association\",\"A constant value for all points\"]]","Positive"],
  "D1-PSD-04-Q2": ["evaluate_regression_prediction","2×4+3=11","A model for y is y=2x+3. What is predicted at x=4?","[\"\",[\"8\",\"9\",\"11\",\"14\"]]","11"],
  "D1-PSD-04-Q3": ["slope_from_two_points","(6−2)/(3−1)=2","A line of best fit passes through (1,2) and (3,6). What is its slope?","[\"\",[\"1\",\"2\",\"3\",\"4\"]]","2"],
  "D1-PSD-04-Q4": ["identify_possible_confounder","Warmer weather may increase both sales and swimming exposure","A city observes that ice cream sales and swimming accidents both increase in summer. What conclusion is justified by this association alone?","[\"\",[\"Ice cream causes accidents\",\"Accidents cause ice cream sales\",\"Both variables may respond to warmer weather\",\"The two variables must be independent\"]]","Both variables may respond to warmer weather"],
  "D1-PSD-04-Q5": ["evaluate_regression_prediction","5+1.5×10=20","A fitted line is y=5+1.5x, where x is hours practiced and y is expected points. What is predicted for 10 hours?","[\"\",[\"15\",\"17.5\",\"20\",\"25\"]]","20"],
  "D1-PSD-05-Q1": ["classical_probability_equal_outcomes","One red sector among four equal sectors","A fair spinner has 4 equal sectors, one colored red. What is P(red)?","[\"\",[\"1/8\",\"1/4\",\"1/2\",\"3/4\"]]","1/4"],
  "D1-PSD-05-Q2": ["classical_probability_equal_outcomes","2,4,6 are three of six equally likely faces","What is the probability of rolling an even number on a fair six-sided die?","[\"\",[\"1/6\",\"1/3\",\"1/2\",\"2/3\"]]","1/2"],
  "D1-PSD-05-Q3": ["classical_probability_equal_outcomes","Three blue among five marbles","A bag has 3 blue and 2 red marbles. One is chosen at random. P(blue)=?","[\"\",[\"2/5\",\"3/5\",\"3/2\",\"2/3\"]]","3/5"],
  "D1-PSD-05-Q4": ["conditional_probability_group_fraction","Among five sports players, three wear glasses","Of 5 students who play sports, 3 wear glasses. If a sports player is selected at random, P(glasses | sports)=?","[\"\",[\"3/8\",\"3/5\",\"5/8\",\"5/3\"]]","3/5"],
  "D1-PSD-05-Q5": ["independent_joint_probability","1/2×1/2=1/4","A fair coin is tossed twice independently. What is the probability of two heads?","[\"\",[\"1/2\",\"1/3\",\"1/4\",\"3/4\"]]","1/4"],
  "D1-PSD-06-Q1": ["identify_simple_random_sample","Simple random sampling gives equal selection chances among options","Which sampling method gives each individual in a population an equal chance of selection?","[\"\",[\"Convenience sample\",\"Simple random sample\",\"Voluntary-response sample\",\"Choosing only top students\"]]","Simple random sample"],
  "D1-PSD-06-Q2": ["sample_size_precision","Comparable larger random sample tends to reduce margin","All else equal, how does a larger well-designed random sample usually affect sampling margin of error?","[\"\",[\"It increases\",\"It tends to decrease\",\"It always becomes zero\",\"It becomes the sample mean\"]]","It tends to decrease"],
  "D1-PSD-06-Q3": ["margin_interval_both_endpoints","60±4 gives 56% to 64%","A poll estimates 60% support with a margin of error ±4 percentage points. Which interval matches the estimate?","[\"\",[\"4%–60%\",\"56%–64%\",\"60%–64%\",\"64%–68%\"]]","56%–64%"],
  "D1-PSD-06-Q4": ["identify_selection_bias","Chess club members may not represent all students","A school surveys only members of its chess club about all students' after-school interests. What is the main concern?","[\"\",[\"The sample may not represent all students\",\"It is always a perfect random sample\",\"The sample is too large\",\"No question can be asked about interests\"]]","The sample may not represent all students"],
  "D1-PSD-06-Q5": ["margin_interval_threshold_inference","52±5 spans 47 to 57; interval includes below 50%","A poll estimates support at 52% with margin of error ±5 percentage points. Does this alone establish that true support is above 50%?","[\"\",[\"Yes, because 52% > 50%\",\"Yes, because sample sizes never matter\",\"No, because the interval includes values below 50%\",\"No, because support must equal 47%\"]]","No, because the interval includes values below 50%"],
  "D1-PSD-07-Q1": ["identify_randomized_causal_design","Randomized controlled experiment supports causal inference","Which study design most directly supports a causal claim about an intervention when well executed?","[\"\",[\"An observational survey\",\"A randomized controlled experiment\",\"A voluntary online poll\",\"A simple correlation graph\"]]","A randomized controlled experiment"],
  "D1-PSD-07-Q2": ["random_sample_generalization","Random sampling from target population supports inference","Which feature most directly helps a sample generalize to the population it represents?","[\"\",[\"Random sampling from the target population\",\"Assigning all participants the same treatment\",\"A colorful graph\",\"Removing all low results\"]]","Random sampling from the target population"],
  "D1-PSD-07-Q3": ["association_not_causation","Association does not exclude other factors","A study finds an association between extra tutoring and higher grades. Without controlling for other factors, what can be concluded?","[\"\",[\"Tutoring always causes higher grades\",\"Higher grades cause tutoring\",\"There is an association; causation is not established\",\"The variables are unrelated\"]]","There is an association; causation is not established"],
  "D1-PSD-07-Q4": ["identify_confounder","Temperature may influence both sales variables","Why might both sunscreen sales and ice cream sales rise on hot days?","[\"\",[\"Buying sunscreen causes ice cream sales\",\"Temperature is a possible confounding factor\",\"The data must be incorrect\",\"No variable influences either outcome\"]]","Temperature is a possible confounding factor"],
  "D1-PSD-07-Q5": ["random_assignment_causal_inference","Random allocation helps balance pre-treatment variables on average","A school randomly assigns 60 students to either a new math course or a standard course, then compares later test scores. What is the main purpose of random assignment?","[\"\",[\"Make the groups comparable on average before treatment\",\"Ensure everyone scores 100%\",\"Guarantee a nationally representative sample\",\"Remove the need to measure scores\"]]","Make the groups comparable on average before treatment"],
  "D1-GEO-01-Q1": ["supplementary_angle","180−110=70°","Two angles form a straight line. If one angle is 110°, what is the other?","[\"\",[\"60°\",\"70°\",\"90°\",\"110°\"]]","70°"],
  "D1-GEO-01-Q2": ["vertical_angle_equality","Vertical opposite angles are equal","Two lines intersect, making vertical opposite angles. One angle is 42°. What is its vertical opposite angle?","[\"\",[\"42°\",\"48°\",\"138°\",\"180°\"]]","42°"],
  "D1-GEO-01-Q3": ["triangle_angle_sum","180−50−60=70°","A triangle has angles of 50° and 60°. What is its third angle?","[\"\",[\"60°\",\"70°\",\"80°\",\"110°\"]]","70°"],
  "D1-GEO-01-Q4": ["triangle_exterior_angle_missing_interior","120−50=70°","An exterior angle of a triangle is 120°. One remote interior angle is 50°. Find the other remote interior angle.","[\"\",[\"50°\",\"60°\",\"70°\",\"120°\"]]","70°"],
  "D1-GEO-01-Q5": ["parallel_corresponding_angles","Corresponding angles on parallel lines are equal","Two parallel lines are cut by a transversal. One corresponding angle is 75°. What is the matching corresponding angle?","[\"\",[\"15°\",\"75°\",\"105°\",\"180°\"]]","75°"],
  "D1-GEO-02-Q1": ["rectangle_area","8×5=40","Find the area of a rectangle 8 units long and 5 units wide.","[\"\",[\"13\",\"26\",\"40\",\"80\"]]","40"],
  "D1-GEO-02-Q2": ["triangle_area","10×7/2=35 cm²","Find the area of a triangle with base 10 cm and perpendicular height 7 cm.","[\"\",[\"17 cm²\",\"35 cm²\",\"70 cm²\",\"140 cm²\"]]","35 cm²"],
  "D1-GEO-02-Q3": ["circle_area_radius","π×3²=9π","What is the area of a circle with radius 3 units?","[\"\",[\"3π\",\"6π\",\"9π\",\"18π\"]]","9π"],
  "D1-GEO-02-Q4": ["rectangular_prism_volume","2×3×4=24","What is the volume of a rectangular prism of side lengths 2, 3 and 4?","[\"\",[\"9\",\"18\",\"24\",\"36\"]]","24"],
  "D1-GEO-02-Q5": ["similar_figure_area_scale","New side 2×3=6 cm; area 36 cm²","A square has side length 2 cm and is enlarged by a linear scale factor of 3. What is the new area?","[\"\",[\"12 cm²\",\"18 cm²\",\"24 cm²\",\"36 cm²\"]]","36 cm²"],
  "D1-GEO-03-Q1": ["pythagorean_hypotenuse","√(3²+4²)=5","A right triangle has legs of length 3 and 4. Find its hypotenuse.","[\"\",[\"5\",\"6\",\"7\",\"12\"]]","5"],
  "D1-GEO-03-Q2": ["sine_opposite_hypotenuse","6/10=3/5","For acute angle θ in a right triangle, the opposite side is 6 and hypotenuse 10. What is sin θ?","[\"\",[\"3/5\",\"3/4\",\"5/3\",\"4/5\"]]","3/5"],
  "D1-GEO-03-Q3": ["tangent_opposite_adjacent","4/3","For an acute angle θ, the opposite leg is 4 and the adjacent leg is 3. What is tan θ?","[\"\",[\"3/5\",\"3/4\",\"4/3\",\"5/4\"]]","4/3"],
  "D1-GEO-03-Q4": ["unit_circle_sine_special_angle","sin30°=1/2","What is sin 30°?","[\"\",[\"0\",\"1/2\",\"√2/2\",\"1\"]]","1/2"],
  "D1-GEO-03-Q5": ["pythagorean_missing_leg","√(10²−6²)=8 m","A 10-meter ladder rests against a vertical wall. Its foot is 6 meters from the wall. How high does it reach?","[\"\",[\"4 m\",\"6 m\",\"8 m\",\"12 m\"]]","8 m"],
  "D1-GEO-04-Q1": ["circle_circumference_radius","2π×5=10π cm","A circle has radius 5 cm. What is its circumference?","[\"\",[\"5π cm\",\"10π cm\",\"25π cm\",\"50π cm\"]]","10π cm"],
  "D1-GEO-04-Q2": ["circle_area_from_diameter","r=5; πr²=25π cm²","A circle has diameter 10 cm. What is its area?","[\"\",[\"10π cm²\",\"20π cm²\",\"25π cm²\",\"100π cm²\"]]","25π cm²"],
  "D1-GEO-04-Q3": ["sector_area_degree_fraction","90/360×π×4²=4π cm²","A sector has central angle 90° and circle radius 4 cm. What is its area?","[\"\",[\"2π cm²\",\"4π cm²\",\"8π cm²\",\"16π cm²\"]]","4π cm²"],
  "D1-GEO-04-Q4": ["circumference_linear_scaling","C=2πr, so doubling r doubles C","If a circle's radius doubles, what happens to its circumference?","[\"\",[\"It halves\",\"It doubles\",\"It triples\",\"It quadruples\"]]","It doubles"],
  "D1-GEO-04-Q5": ["arc_length_degree_fraction","60/360×2π×6=2π cm","Find the length of a 60° arc in a circle of radius 6 cm.","[\"\",[\"π cm\",\"2π cm\",\"6π cm\",\"12π cm\"]]","2π cm"],
  "PV2-MIX-ALG-01": ["solve_two_step_linear","3x=18, x=6","What value of x satisfies\n\n3x+7=25","[\"\",[\"4\",\"5\",\"6\",\"8\"]]","6"],
  "PV2-MIX-ALG-02": ["solve_linear_both_sides","3x=21, x=7","Solve:\n\n5x-9=2x+12","[\"\",[]]","7"],
  "PV2-MIX-ALG-03": ["identity_match_coefficients_constants","kx+2k=4x+8 requires k=4","For what value of k does the equation have infinitely many solutions?\n\nk(x+2)=4x+8","[\"\",[\"2\",\"4\",\"6\",\"8\"]]","4"],
  "PV2-MIX-ALG-04": ["recognize_inconsistent_equation","Cancel 3x; 5=−2 is impossible","Which equation has no solution?","[\"\",[\"2x+3=11\",\"4(x+1)=4x+4\",\"3x+5=3x-2\",\"5x-7=2x+8\"]]","3x+5=3x-2"],
  "PV2-MIX-ALG-05": ["slope_from_two_points","(11−3)/(6−2)=2","A line passes through (2,3) and (6,11). What is its slope?","[\"\",[]]","2"],
  "PV2-MIX-ALG-06": ["read_initial_value","At x=0, y=7","What is the y-intercept of\n\ny=-3x+7","[\"\",[\"-3\",\"-7\",\"3\",\"7\"]]","7"],
  "PV2-MIX-ALG-07": ["intercept_from_point_slope","5=4×2+b, b=−3","A line has slope 4 and passes through (2,5). Which equation represents the line?","[\"\",[\"y=4x+3\",\"y=4x-3\",\"y=2x+1\",\"y=5x-2\"]]","y=4x-3"],
  "PV2-MIX-ALG-08": ["calculate_x_intercept","Set y=0; 2x=12","For the line\n\n2x+3y=12\nwhat is the x-intercept?","[\"\",[]]","6"],
  "PV2-MIX-ALG-09": ["parallel_line_slope_equality","Parallel lines have the same slope 5/2","A line is parallel to\n\ny=\\frac52x-7.\nWhich value must be its slope?","[\"\",[\"-5/2\",\"-2/5\",\"2/5\",\"5/2\"]]","5/2"],
  "PV2-MIX-ALG-10": ["perpendicular_negative_reciprocal","−1/(−2/3)=3/2","A line has slope -2/3. What is the slope of a perpendicular line?","[\"\",[\"-3/2\",\"2/3\",\"3/2\",\"-2/3\"]]","3/2"],
  "PV2-MIX-ALG-11": ["solve_elimination_add","Add equations; 2x=10","Solve for x:\n\n\\begin{cases}\nx+y=9\\\\\nx-y=1\n\\end{cases}","[\"\",[]]","5"],
  "PV2-MIX-ALG-12": ["solve_substitution","x=5−y; 10−2y+3y=13, y=3","For the system\n\n\\begin{cases}\n2x+3y=13\\\\\nx+y=5\n\\end{cases}\nwhat is the value of y?","[\"\",[]]","3"],
  "PV2-MIX-ALG-13": ["classify_parallel_no_solution","Equal slope 2, distinct intercepts 1 and −4","Which system has no solution?","[\"\",[\"y=2x+1,\\n\\\\quad y=2x-4\",\"y=x+2,\\n\\\\quad y=-x+6\",\"y=3x-1,\\n\\\\quad 2y=6x-2\",\"x+y=8,\\n\\\\quad x-y=2\"]]","y=2x+1,\n\\quad y=2x-4"],
  "PV2-MIX-ALG-14": ["negative_coefficient_inequality","−3x>9; dividing by negative gives x<−3","Solve:\n\n-3x+6>15","[\"\",[\"x>3\",\"x<-3\",\"x>-3\",\"x<3\"]]","x<-3"],
  "PV2-MIX-ALG-15": ["maximize_integer_budget","35+12n≤119 implies n≤7","A student has $119. A calculator costs $35, and each notebook costs $12. What is the greatest number of notebooks the student can buy if the total cost cannot exceed $119?","[\"\",[]]","7"],
  "PV2-MIX-ALG-16": ["check_point_strict_inequality","For (2,4), 4>2×2−1","Which point satisfies\n\ny>2x-1?","[\"\",[\"(2,2)\",\"(2,3)\",\"(2,4)\",\"(3,4)\"]]","(2,4)"],
  "PV2-MIX-ALG-17": ["evaluate_linear_function","4×6−7=17","If\n\nf(x)=4x-7,\nwhat is f(6)?","[\"\",[]]","17"],
  "PV2-MIX-ALG-18": ["construct_linear_model","Initial amount 120 plus 8 per minute","A water tank contains 120 liters and is filled at a constant rate of 8 liters per minute. Which expression gives the amount A(t) after t minutes?","[\"\",[\"A(t)=120-8t\",\"A(t)=8+120t\",\"A(t)=120+8t\",\"A(t)=128t\"]]","A(t)=120+8t"],
  "PV2-MIX-ALG-19": ["identity_match_coefficients_constants","k−1=3 gives k=4; constants already match","For what value of k does\n\n(k-1)x+4=3x+4\nhave infinitely many solutions?","[\"\",[]]","4"],
  "PV2-MIX-ALG-20": ["model_fixed_plus_rate","18+5m=63, m=9","A subscription charges a one-time fee of $18 plus $5 per month. The total cost was $63. How many months was the subscription active?","[\"\",[]]","9"],
  "PV2-MIX-ADV-01": ["factor_quadratic_larger_root","(x−2)(x−3)=0; larger 3","What is the larger solution of\nx^2-5x+6=0?","[\"\",[]]","3"],
  "PV2-MIX-ADV-02": ["read_quadratic_vertex","Vertex form gives (4,−7)","What is the vertex of\ny=(x-4)^2-7?","[\"\",[\"(-4,-7)\",\"(4,-7)\",\"(4,7)\",\"(-4,7)\"]]","(4,-7)"],
  "PV2-MIX-ADV-03": ["discriminant_zero_parameter","16−4k=0 gives k=4","For what value of k does\nx^2+4x+k=0\nhave exactly one real solution?","[\"\",[]]","4"],
  "PV2-MIX-ADV-04": ["factor_difference_of_squares","x²−9=(x−3)(x+3)","Which expression is equivalent to x^2-9?","[\"\",[\"(x-9)(x+1)\",\"(x-3)^2\",\"(x-3)(x+3)\",\"(x+9)(x-1)\"]]","(x-3)(x+3)"],
  "PV2-MIX-ADV-05": ["cancel_common_factor_preserve_domain","2x(x+3)/(2x)=x+3 for x≠0","For x\\ne0, which expression is equivalent to\n\\frac{2x^2+6x}{2x}?","[\"\",[\"x+3\",\"x+6\",\"2x+3\",\"x^2+3\"]]","x+3"],
  "PV2-MIX-ADV-06": ["factor_theorem_unknown_coefficient","P(2)=4+2k−6=0, k=1","If (x-2) is a factor of\nP(x)=x^2+kx-6,\nwhat is k?","[\"\",[]]","1"],
  "PV2-MIX-ADV-07": ["remainder_theorem_evaluation","P(2)=8−8+5=5","What is the remainder when\nP(x)=x^3-4x+5\nis divided by (x-2)?","[\"\",[]]","5"],
  "PV2-MIX-ADV-08": ["construct_exponential_growth_model","Initial 500, yearly multiplier 1.08","A population starts at 500 and grows by 8% each year. Which model represents the population after t years?","[\"\",[\"500(0.92)^t\",\"500(1.08)^t\",\"508^t\",\"500+8t\"]]","500(1.08)^t"],
  "PV2-MIX-ADV-09": ["construct_exponential_decay_model","Initial 1200, yearly multiplier 0.85","A machine worth $1200 loses 15% of its value each year. Which model gives its value after t years?","[\"\",[\"1200(1.15)^t\",\"1200(0.15)^t\",\"1200(0.85)^t\",\"1200-15t\"]]","1200(0.85)^t"],
  "PV2-MIX-ADV-10": ["solve_exponential_common_base","16=2⁴; x+1=4","Solve:\n2^{x+1}=16","[\"\",[]]","3"],
  "PV2-MIX-ADV-11": ["solve_rational_equation_cross_multiply","3=6(x−1), x=3/2, allowed","Solve:\n\\frac{3}{x-1}=6","[\"\",[]]","3/2"],
  "PV2-MIX-ADV-12": ["rational_domain_factor_denominator","x²−9=(x−3)(x+3); both zeros excluded","For\n\\frac{x+2}{x^2-9},\nwhich values are excluded from the domain?","[\"\",[\"-2 only\",\"3 only\",\"-3 and 3\",\"-2 and 2\"]]","-3 and 3"],
  "PV2-MIX-ADV-13": ["solve_isolated_radical_constant","x+5=16 gives x=11","Solve:\n\\sqrt{x+5}=4","[\"\",[]]","11"],
  "PV2-MIX-ADV-14": ["radical_equation_check_extraneous","x≥2; x=(x−2)² gives candidates 1,4; only 4 allowed","Solve:\n\\sqrt{x}=x-2","[\"\",[]]","4"],
  "PV2-MIX-ADV-15": ["absolute_value_symmetric_root_sum","2x−3=±7 gives roots 5 and −2; sum 3","The equation\n|2x-3|=7\nhas two solutions. What is the sum of the solutions?","[\"\",[]]","3"],
  "PV2-MIX-ADV-16": ["intersect_parabola_horizontal_count","x²=4 gives two roots ±2","How many real solutions does the system have?\ny=x^2\ny=4","[\"\",[\"0\",\"1\",\"2\",\"4\"]]","2"],
  "PV2-MIX-ADV-17": ["intersect_line_parabola_positive_root","x²−2x−3=(x−3)(x+1); positive 3","One intersection of\ny=x^2\nand\ny=2x+3\nhas positive x-coordinate. What is that x-coordinate?","[\"\",[]]","3"],
  "PV2-MIX-ADV-18": ["select_vertex_form_for_extremum","At x=h, y=k; sign of a determines max or min","Which form most directly shows the maximum or minimum value of a quadratic function?","[\"\",[\"ax^2+bx+c\",\"a(x-r_1)(x-r_2)\",\"a(x-h)^2+k\",\"mx+b\"]]","a(x-h)^2+k"],
  "PV2-MIX-ADV-19": ["quadratic_root_gap_and_product","Sum 6 and gap 4 give roots 1,5; product k=5","The quadratic\nx^2-6x+k=0\nhas roots that differ by 4. What is k?","[\"\",[]]","5"],
  "PV2-MIX-ADV-20": ["cancel_common_factor_solve_with_domain","For x≠2, x+2=7 gives x=5","For x\\ne2, solve\n\\frac{x^2-4}{x-2}=7.","[\"\",[]]","5"],
  "PV2-MIX-PSD-01": ["part_to_whole_ratio","Boys 3/8 of 40=15","The ratio of boys to girls in a club is 3:5. There are 40 students total. How many are boys?","[\"\",[]]","15"],
  "PV2-MIX-PSD-02": ["compute_speed","180/3=60 mph","A car travels 180 miles in 3 hours at a constant speed. What is the speed in miles per hour?","[\"\",[]]","60"],
  "PV2-MIX-PSD-03": ["convert_time_units","2.5×60=150","How many minutes are in 2.5 hours?","[\"\",[]]","150"],
  "PV2-MIX-PSD-04": ["apply_percent_increase","80×1.15=92","An item costs $80. Its price increases by 15%. What is the new price, in dollars?","[\"\",[]]","92"],
  "PV2-MIX-PSD-05": ["reverse_percent_increase","120/1.2=100","After a 20% increase, a price is $120. What was the original price?","[\"\",[]]","100"],
  "PV2-MIX-PSD-06": ["calculate_relative_percent_increase","15/50×100=30%","A quantity increases from 50 to 65. What is the percent increase?","[\"\",[]]","30%"],
  "PV2-MIX-PSD-07": ["calculate_arithmetic_mean","(4+7+9+10)/4=7.5","What is the mean of 4, 7, 9, 10?","[\"\",[]]","7.5"],
  "PV2-MIX-PSD-08": ["recover_missing_value_from_mean","5×12−50=10","Five numbers have a mean of 12. Four of the numbers have a sum of 50. What is the fifth number?","[\"\",[]]","10"],
  "PV2-MIX-PSD-09": ["calculate_median_odd","Third of five ordered values is 8","What is the median of 3, 5, 8, 9, 20?","[\"\",[\"5\",\"8\",\"9\",\"20\"]]","8"],
  "PV2-MIX-PSD-10": ["calculate_interquartile_range","Q1=(4+6)/2=5; Q3=(12+14)/2=13; IQR=8","For the data set\n2, 4, 6, 8, 10, 12, 14, 16\nwhat is the interquartile range (IQR)? Use the median of each half to calculate Q1 and Q3.","[\"\",[]]","8"],
  "PV2-MIX-PSD-11": ["compare_standard_deviation","Values 0,10,20 have the greatest dispersion among choices","Which data set has the greater standard deviation?","[\"\",[\"9, 10, 11\",\"0, 10, 20\",\"They have the same standard deviation\",\"Cannot be determined\"]]","0, 10, 20"],
  "PV2-MIX-PSD-12": ["identify_positive_association","Score tends to increase with study time","As study time increases, test score tends to increase. Which type of association best describes the relationship?","[\"\",[\"Positive\",\"Negative\",\"None\",\"Causal by definition\"]]","Positive"],
  "PV2-MIX-PSD-13": ["evaluate_regression_prediction","2.5×8+4=24","A line of best fit is\n\ny=2.5x+4.\nWhat value does the model predict when x=8?","[\"\",[]]","24"],
  "PV2-MIX-PSD-14": ["calculate_residual","22−24=−2","For x=8, a model predicts 24, but the observed value is 22. What is the residual observed - predicted?","[\"\",[]]","-2"],
  "PV2-MIX-PSD-15": ["classical_probability_equal_outcomes","3 red out of 10; 3/10","A bag contains 3 red balls and 7 blue balls. One ball is selected at random. What is the probability of selecting a red ball? Enter a decimal or fraction.","[\"\",[]]","3/10"],
  "PV2-MIX-PSD-16": ["conditional_probability_group_fraction","Among 24 female students, 10 play soccer; 10/24=5/12","In a group of 40 students, 24 are female. Of the female students, 10 play soccer. What is P(soccer | female)?","[\"\",[]]","5/12"],
  "PV2-MIX-PSD-17": ["random_sample_generalization","Random selection from full roster covers target population","A school wants to estimate the fraction of all its students who prefer a later start time. Which method is most likely to produce a representative sample?","[\"\",[\"Ask only members of the debate team\",\"Ask the first 100 students entering the cafeteria\",\"Randomly select students from the complete school roster\",\"Post an optional online poll and use whoever responds\"]]","Randomly select students from the complete school roster"],
  "PV2-MIX-PSD-18": ["margin_interval_both_endpoints","62−4=58; 62+4=66","A poll estimates support at 62% with a margin of error of ±4 percentage points. Which interval is consistent with the estimate?","[\"\",[\"54%–58%\",\"58%–66%\",\"60%–64%\",\"62%–68%\"]]","58%–66%"],
  "PV2-MIX-PSD-19": ["sample_size_precision","Comparable larger random sample reduces sampling uncertainty","All else equal, what generally happens to the margin of error when the random sample size becomes much larger?","[\"\",[\"It increases\",\"It decreases\",\"It always becomes zero\",\"It becomes unrelated to sample size\"]]","It decreases"],
  "PV2-MIX-PSD-20": ["random_assignment_causal_inference","Random assignment helps balance confounders and supports causal inference for study participants","Researchers randomly assign participants to receive either a new study method or the usual study method. The new-method group later performs significantly better. Which conclusion is best supported?","[\"\",[\"The study proves the method works for every student everywhere.\",\"Random assignment strengthens a causal conclusion about the treatment for the studied population.\",\"The result shows only correlation because experiments cannot support causation.\",\"The result can automatically be generalized to every population.\"]]","Random assignment strengthens a causal conclusion about the treatment for the studied population."],
  "PV2-MIX-GEO-01": ["rectangle_area","12×7=84","A rectangle has length 12 and width 7. What is its area?","[\"\",[]]","84"],
  "PV2-MIX-GEO-02": ["rectangle_perimeter","2(5+9)=28","A rectangle has side lengths 5 and 9. What is its perimeter?","[\"\",[]]","28"],
  "PV2-MIX-GEO-03": ["triangle_area","10×7/2=35","A triangle has base 10 and height 7. What is its area?","[\"\",[]]","35"],
  "PV2-MIX-GEO-04": ["cube_surface_area","6×4²=96","A cube has side length 4. What is its total surface area?","[\"\",[]]","96"],
  "PV2-MIX-GEO-05": ["circle_circumference_radius","2π×6=12π","A circle has radius 6. What is its circumference?","[\"\",[\"6π\",\"12π\",\"18π\",\"36π\"]]","12π"],
  "PV2-MIX-GEO-06": ["circle_area_from_diameter","r=10/2=5; πr²=25π","A circle has diameter 10. What is its area?","[\"\",[\"10π\",\"20π\",\"25π\",\"100π\"]]","25π"],
  "PV2-MIX-GEO-07": ["arc_length_degree_fraction","90/360×2π×8=4π","A circle has radius 8. What is the length of a 90° arc?","[\"\",[\"2π\",\"4π\",\"8π\",\"16π\"]]","4π"],
  "PV2-MIX-GEO-08": ["sector_area_degree_fraction","60/360×π×6²=6π","A circle has radius 6. What is the area of a 60° sector?","[\"\",[\"3π\",\"6π\",\"12π\",\"18π\"]]","6π"],
  "PV2-MIX-GEO-09": ["radius_tangent_perpendicular","Radius to tangent forms 90 degrees","A radius is drawn to the point where a tangent touches a circle. What angle is formed between the radius and tangent?","[\"\",[\"30°\",\"45°\",\"60°\",\"90°\"]]","90°"],
  "PV2-MIX-GEO-10": ["circle_equation_from_center_radius","(x−3)²+(y+2)²=25","Which equation represents a circle centered at (3,-2) with radius 5?","[\"\",[\"(x+3)^2+(y-2)^2=25\",\"(x-3)^2+(y+2)^2=25\",\"(x-3)^2+(y+2)^2=5\",\"(x+3)^2+(y-2)^2=5\"]]","(x-3)^2+(y+2)^2=25"],
  "PV2-MIX-GEO-11": ["circle_complete_square_radius","(x−3)²+(y+2)²=25, r=5","The equation\n\nx^2+y^2-6x+4y-12=0\nrepresents a circle. What is its radius?","[\"\",[]]","5"],
  "PV2-MIX-GEO-12": ["triangle_angle_sum","180−50−60=70°","Two angles of a triangle are 50° and 60°. What is the third angle?","[\"\",[]]","70°"],
  "PV2-MIX-GEO-13": ["triangle_exterior_angle_sum","35+65=100°","The two remote interior angles of a triangle are 35° and 65°. What is the corresponding exterior angle?","[\"\",[]]","100°"],
  "PV2-MIX-GEO-14": ["similar_triangle_corresponding_side","8×3/2=12","Two similar triangles have a scale factor of 3/2 from the smaller triangle to the larger triangle. A side of the smaller triangle has length 8. What is the corresponding side length of the larger triangle?","[\"\",[]]","12"],
  "PV2-MIX-GEO-15": ["pythagorean_hypotenuse","√(6²+8²)=10","A right triangle has legs 6 and 8. What is the hypotenuse?","[\"\",[]]","10"],
  "PV2-MIX-GEO-16": ["special_triangle_45_45_90","Hypotenuse=7√2","In a 45°-45°-90° triangle, each leg has length 7. What is the hypotenuse?","[\"\",[\"7\",\"7√2\",\"14\",\"14√2\"]]","7√2"],
  "PV2-MIX-GEO-17": ["special_triangle_30_60_90","Hypotenuse=2×5=10","In a 30°-60°-90° triangle, the shortest side has length 5. What is the hypotenuse?","[\"\",[]]","10"],
  "PV2-MIX-GEO-18": ["sine_opposite_hypotenuse","6/10=3/5","In a right triangle, relative to angle θ, the opposite side has length 6 and the hypotenuse has length 10. What is sin θ? Enter a fraction or decimal.","[\"\",[]]","3/5"],
  "PV2-MIX-GEO-19": ["complementary_trig_identity","sin35°=cos55°","Which expression is equal to sin(35°)?","[\"\",[\"cos(35°)\",\"cos(55°)\",\"sin(55°)\",\"tan(55°)\"]]","cos(55°)"],
  "PV2-MIX-GEO-20": ["degrees_to_radians","150×π/180=5π/6","Which radian measure is equivalent to 150°?","[\"\",[\"π/6\",\"π/3\",\"5π/6\",\"3π/2\"]]","5π/6"],
  "PV2-TIMED-1-01": ["solve_two_step_linear","7x=35, x=5","What value of x satisfies\n\n7x-5=30?","[\"\",[\"3\",\"5\",\"7\",\"25\"]]","5"],
  "PV2-TIMED-1-02": ["slope_from_two_points","(12−4)/(5−1)=2","A line passes through (1,4) and (5,12). What is the slope of the line?","[\"\",[]]","2"],
  "PV2-TIMED-1-03": ["construct_slope_intercept_equation","m=−3 and b=8 gives y=−3x+8","Which equation represents a line with slope -3 and y-intercept 8?","[\"\",[\"y=8x-3\",\"y=-3x+8\",\"y=3x-8\",\"y=-8x+3\"]]","y=-3x+8"],
  "PV2-TIMED-1-04": ["solve_elimination_add","2x=14, x=7","Solve for x:\n\n\\begin{cases}\nx+y=11\\\\\nx-y=3\n\\end{cases}","[\"\",[]]","7"],
  "PV2-TIMED-1-05": ["negative_coefficient_inequality","−2x≤6 gives x≥−3","Solve the inequality:\n\n-2x+4\\le10","[\"\",[\"x\\\\le-3\",\"x\\\\ge-3\",\"x\\\\le3\",\"x\\\\ge3\"]]","x\\ge-3"],
  "PV2-TIMED-1-06": ["factor_quadratic_integer_roots","3+4=7 and 3×4=12","Which expression is equivalent to\n\nx^2+7x+12?","[\"\",[\"(x+3)(x+4)\",\"(x-3)(x-4)\",\"(x+2)(x+6)\",\"(x-2)(x-6)\"]]","(x+3)(x+4)"],
  "PV2-TIMED-1-07": ["factor_quadratic_larger_root","(x−3)(x−5)=0, larger root 5","What is the larger solution of\n\nx^2-8x+15=0?","[\"\",[]]","5"],
  "PV2-TIMED-1-08": ["read_quadratic_vertex","Vertex (−2,−9)","The graph of\n\ny=(x+2)^2-9\n\nhas vertex at","[\"\",[\"(2,-9)\",\"(-2,-9)\",\"(-2,9)\",\"(2,9)\"]]","(-2,-9)"],
  "PV2-TIMED-1-09": ["solve_exponential_common_base","27=3³","If\n\n3^{x}=27,\n\nwhat is x?","[\"\",[]]","3"],
  "PV2-TIMED-1-10": ["construct_exponential_decay_model","900 initial times 0.88 each year","A quantity begins at 900 and decreases by 12% each year. Which model represents the quantity after t years?","[\"\",[\"900(1.12)^t\",\"900(0.88)^t\",\"900(0.12)^t\",\"900-12t\"]]","900(0.88)^t"],
  "PV2-TIMED-1-11": ["solve_isolated_radical_constant","x+1=25; x=24","Solve:\n\n\\sqrt{x+1}=5","[\"\",[]]","24"],
  "PV2-TIMED-1-12": ["rational_domain_factor_denominator","Denominator factors (x−4)(x+4)","For\n\n\\frac{x+1}{x^2-16},\n\nwhich values are excluded from the domain?","[\"\",[\"-1 only\",\"4 only\",\"-4 and 4\",\"-1 and 1\"]]","-4 and 4"],
  "PV2-TIMED-1-13": ["apply_percent_discount","150×0.8=120","A jacket originally costs $150 and is discounted by 20%. What is the sale price, in dollars?","[\"\",[]]","120"],
  "PV2-TIMED-1-14": ["compare_outlier_effect_on_center","High value 20 shifts arithmetic mean; median less sensitive","The data set is\n\n4, 6, 7, 8, 20\n\nWhich statistic is most affected by the value 20?","[\"\",[\"Median\",\"Mean\",\"Number of observations\",\"Mode\"]]","Mean"],
  "PV2-TIMED-1-15": ["margin_interval_both_endpoints","54±3 gives 51% to 57%","A survey of 500 randomly selected voters estimates that 54% support a proposal, with a margin of error of ±3 percentage points. Which interval is consistent with the estimate?","[\"\",[\"48%–51%\",\"51%–57%\",\"53%–55%\",\"54%–60%\"]]","51%–57%"],
  "PV2-TIMED-1-16": ["pythagorean_hypotenuse","√(81+144)=15","A right triangle has legs of lengths 9 and 12. What is the length of the hypotenuse?","[\"\",[]]","15"],
  "PV2-TIMED-1-17": ["special_triangle_30_60_90","2×6=12","In a 30°-60°-90° triangle, the shortest side has length 6. What is the hypotenuse?","[\"\",[\"6\",\"6√2\",\"6√3\",\"12\"]]","12"],
  "PV2-TIMED-1-18": ["circle_area_radius","π×5²=25π","A circle has radius 5. What is its area?","[\"\",[\"5π\",\"10π\",\"25π\",\"50π\"]]","25π"],
  "PV2-TIMED-1-19": ["circle_radius_standard_form","r²=49 gives r=7","A circle is represented by\n\n(x-4)^2+(y+1)^2=49.\n\nWhat is its radius?","[\"\",[]]","7"],
  "PV2-TIMED-1-20": ["construct_linear_model","Fixed 6 plus 2.5 per mile","A taxi charges a fixed fee of $6 plus $2.50 per mile. Which function gives total cost C for m miles?","[\"\",[\"C=6m+2.5\",\"C=2.5m+6\",\"C=8.5m\",\"C=6-2.5m\"]]","C=2.5m+6"],
  "PV2-TIMED-1-21": ["discriminant_zero_parameter","100−4k=0 gives k=25","For what value of k does\n\nx^2-10x+k=0\n\nhave exactly one real solution?","[\"\",[]]","25"],
  "PV2-TIMED-1-22": ["random_assignment_causal_inference","Random assignment helps balance confounding variables between groups","A researcher randomly assigns participants to either a treatment group or a control group. Why is random assignment important?","[\"\",[\"It guarantees a representative sample of the entire population.\",\"It helps balance lurking variables between treatment groups and strengthens causal inference.\",\"It guarantees that the treatment will work.\",\"It eliminates all sampling error.\"]]","It helps balance lurking variables between treatment groups and strengthens causal inference."],
  "PV2-TIMED-2-01": ["identity_match_coefficients_constants","a−2=4 gives a=6","For what value of a does\n\n(a-2)x+5=4x+5\n\nhave infinitely many solutions?","[\"\",[]]","6"],
  "PV2-TIMED-2-02": ["perpendicular_negative_reciprocal","Negative reciprocal of −1/3 is 3","The line\n\n2x+6y=12\n\nhas slope -1/3. What is the slope of a line perpendicular to it?","[\"\",[\"-3\",\"-1/3\",\"1/3\",\"3\"]]","3"],
  "PV2-TIMED-2-03": ["solve_substitution","3x+2(x+2)=16; 5x=12","For the system\n\n\\begin{cases}\n3x+2y=16\\\\\ny=x+2\n\\end{cases}\n\nwhat is the value of x?","[\"\",[]]","12/5"],
  "PV2-TIMED-2-04": ["maximize_integer_budget","65+30h≤245 gives h≤6","A repair service charges a fixed fee of $65 plus $30 per hour. A customer can spend at most $245. What is the greatest whole number of hours the customer can purchase?","[\"\",[]]","6"],
  "PV2-TIMED-2-05": ["evaluate_linear_function_from_two_points","Slope (16−7)/3=3; f(8)=16+9=25","A linear function satisfies\n\nf(2)=7\n\nand\n\nf(5)=16.\n\nWhat is f(8)?","[\"\",[]]","25"],
  "PV2-TIMED-2-06": ["discriminant_zero_two_parameters","(k−2)²=36, hence k=8 or −4","For which values of k does\n\nx^2+(k-2)x+9=0\n\nhave exactly one real solution?","[\"\",[\"k=8 only\",\"k=-4 only\",\"k=8 or k=-4\",\"k=6 or k=-6\"]]","k=8 or k=-4"],
  "PV2-TIMED-2-07": ["quadratic_vertex_from_standard_form","x²−8x+13=(x−4)²−3","What is the vertex of\n\ny=x^2-8x+13?","[\"\",[\"(4,-3)\",\"(-4,-3)\",\"(4,3)\",\"(8,13)\"]]","(4,-3)"],
  "PV2-TIMED-2-08": ["quadratic_missing_root_vieta","Root sum 9; r=9−2=7","The roots of\n\nx^2-9x+14=0\n\nare 2 and r. What is r?","[\"\",[]]","7"],
  "PV2-TIMED-2-09": ["factor_theorem_unknown_coefficient","P(2)=8+4k−8−8=0; k=2","If (x-2) is a factor of\n\nP(x)=x^3+kx^2-4x-8,\n\nwhat is the value of k?","[\"\",[]]","2"],
  "PV2-TIMED-2-10": ["convert_multi_period_growth_factor","484/400=1.21; √1.21=1.1, annual growth 10%","A quantity grows from 400 to 484 in exactly 2 years at a constant annual percentage rate. What is the annual growth rate?","[\"\",[\"5%\",\"10%\",\"21%\",\"42%\"]]","10%"],
  "PV2-TIMED-2-11": ["exponent_sum_rule","3×2^(x+2)=3×4×2^x","Which expression is equivalent to\n\n3\\cdot2^{x+2}?","[\"\",[\"12\\\\cdot2^x\",\"6\\\\cdot2^x\",\"3\\\\cdot4^x\",\"2^{3x+2}\"]]","12\\cdot2^x"],
  "PV2-TIMED-2-12": ["solve_rational_equation_cross_multiply","x+1=2x−4, x=5≠2","Solve:\n\n\\frac{x+1}{x-2}=2","[\"\",[]]","5"],
  "PV2-TIMED-2-13": ["radical_equation_check_extraneous","x²−2x−3=0 gives 3,−1; only 3 nonnegative","Solve:\n\n\\sqrt{2x+3}=x","[\"\",[]]","3"],
  "PV2-TIMED-2-14": ["absolute_value_strict_inside_interval","−3<x−4<3 gives 1<x<7","Which inequality is equivalent to\n\n|x-4|<3?","[\"\",[\"x<1 or x>7\",\"1<x<7\",\"-3<x<3\",\"x>7\"]]","1<x<7"],
  "PV2-TIMED-2-15": ["weighted_combined_mean","(20×70+30×80)/50=76","A class of 20 students has an average score of 70. Another class of 30 students has an average score of 80. What is the average score of all 50 students combined?","[\"\",[]]","76"],
  "PV2-TIMED-2-16": ["dependent_draw_without_replacement","4/10×3/9=2/15","A bag contains 4 red balls and 6 blue balls. Two balls are drawn without replacement. What is the probability that both balls are red? Enter a fraction or decimal.","[\"\",[]]","2/15"],
  "PV2-TIMED-2-17": ["sample_size_precision","With comparable random design, 1600 usually has smaller margin than 100","Two independent random samples estimate the same population proportion. Sample A has n=100; Sample B has n=1600. Under otherwise similar conditions, which statement is most reasonable?","[\"\",[\"Sample A should generally have the smaller margin of error.\",\"Sample B should generally have the smaller margin of error.\",\"Both must have identical margins of error.\",\"Sample size has no connection to sampling variability.\"]]","Sample B should generally have the smaller margin of error."],
  "PV2-TIMED-2-18": ["calculate_residual","30−27=3","A quadratic model predicts a value of 27, while the observed value is 30. What is the residual observed - predicted?","[\"\",[]]","3"],
  "PV2-TIMED-2-19": ["similar_triangle_corresponding_side","Scale 15/10=1.5; 8×1.5=12","A right triangle with side lengths 6, 8, 10 is similar to a larger triangle whose hypotenuse is 15. What is the length corresponding to the side of length 8?","[\"\",[]]","12"],
  "PV2-TIMED-2-20": ["point_circle_membership","(5−2)²+(3+1)²=9+16=25","A circle has center (2,-1) and radius 5. Which point lies on the circle?","[\"\",[\"(2,5)\",\"(5,3)\",\"(6,3)\",\"(-3,-1/2)\"]]","(5,3)"],
  "PV2-TIMED-2-21": ["arc_length_radian_formula","6×π/3=2π","A circle has radius 6. What is the arc length subtended by a central angle of π/3 radians?","[\"\",[\"π\",\"2π\",\"3π\",\"6π\"]]","2π"],
  "PV2-TIMED-2-22": ["sine_from_tangent_ratio","Opposite 3, adjacent 4, hypotenuse 5; sine 3/5","For an acute angle θ in a right triangle,\n\n\\tan\\theta=\\frac34.\n\nWhat is sin θ?","[\"\",[\"3/5\",\"4/5\",\"3/4\",\"4/3\"]]","3/5"],
  "PV2-DR-GEO-area_volume-1-01": ["identify_area_units","Square centimeters measure two-dimensional area","Units cm² usually signal:","[\"\",[\"length\",\"area\",\"volume\",\"rate\"]]","area"],
  "PV2-DR-GEO-area_volume-1-02": ["identify_volume_units","Cubic meters measure three-dimensional volume","Units m³ signal:","[\"\",[\"perimeter\",\"area\",\"volume\",\"angle\"]]","volume"],
  "PV2-DR-GEO-area_volume-1-03": ["rectangle_area","9×4=36","Rectangle length 9, width 4. Find area.","[\"\",[]]","36"],
  "PV2-DR-GEO-area_volume-1-04": ["rectangle_perimeter","2(7+5)=24","Rectangle sides 7 and 5. Find perimeter.","[\"\",[]]","24"],
  "PV2-DR-GEO-area_volume-1-05": ["circle_area_radius","π×5²=25π","Circle radius 5 has area kπ. Find k.","[\"\",[]]","25"],
  "PV2-DR-GEO-area_volume-1-06": ["rectangular_prism_volume","3×4×10=120","Rectangular prism 3×4×10. Find volume.","[\"\",[]]","120"],
  "PV2-DR-GEO-area_volume-1-07": ["cylinder_volume","π×3²×8=72π","Cylinder r=3,h=8 has volume kπ. Find k.","[\"\",[]]","72"],
  "PV2-DR-GEO-area_volume-1-08": ["recognize_constant_cross_section_volume","Prisms and cylinders use base area times perpendicular height","base area × height is a useful volume pattern for:","[\"\",[\"prisms/cylinders\",\"lines\",\"angles\",\"percentages\"]]","prisms/cylinders"],
  "PV2-DR-GEO-area_volume-1-09": ["radius_from_diameter","10/2=5","A circle has diameter 10. Find radius.","[\"\",[]]","5"],
  "PV2-DR-GEO-area_volume-1-10": ["similar_solid_volume_scale","2³=8","All dimensions of a solid double. By what factor does volume change?","[\"\",[]]","8"],
  "PV2-DR-GEO-area_volume-2-01": ["identify_surface_area_application","Paint covers the outer faces, not the interior volume","Asked for paint needed to cover outside of a box. Need:","[\"\",[\"volume\",\"surface area\",\"perimeter\",\"slope\"]]","surface area"],
  "PV2-DR-GEO-area_volume-2-02": ["triangle_area","12×7/2=42","Triangle base12,height7. Find area.","[\"\",[]]","42"],
  "PV2-DR-GEO-area_volume-2-03": ["closed_cylinder_surface_area","2π×2²+2π×2×5=28π","Closed cylinder r=2,h=5 has surface area kπ. Find k.","[\"\",[]]","28"],
  "PV2-DR-GEO-area_volume-2-04": ["prism_volume_base_height","18×7=126","A prism has base area18 and height7. Find volume.","[\"\",[]]","126"],
  "PV2-DR-GEO-area_volume-2-05": ["similar_figure_area_scale","1.5²=2.25","Linear scale factor is 1.5. Find area scale factor.","[\"\",[]]","2.25"],
  "PV2-DR-GEO-area_volume-2-06": ["radius_from_diameter","14/2=7","Circle diameter 14. Which radius belongs in πr²?","[\"\",[\"14\",\"7\",\"28\",\"196\"]]","7"],
  "PV2-DR-GEO-area_volume-2-07": ["rectangular_prism_surface_area","2(3×4+3×5+4×5)=94","Rectangular prism dimensions3,4,5. Find surface area.","[\"\",[]]","94"],
  "PV2-DR-GEO-area_volume-2-08": ["open_box_surface_area","4×3+2×4×2+2×3×2=40","Open-top box dimensions4×3×2. Find surface area excluding top.","[\"\",[]]","40"],
  "PV2-DR-GEO-area_volume-2-09": ["length_scale_from_volume_ratio","Cube root of 64 is 4","Similar solids have volume ratio64:1. Find corresponding length scale factor.","[\"\",[]]","4"],
  "PV2-DR-GEO-area_volume-2-10": ["constant_cylinder_volume_inverse_square","Doubling radius quadruples base area; height becomes 12/4=3","A cylinder keeps same volume. Radius doubles from r to2r. Original height12. Find new height.","[\"\",[]]","3"],
  "PV2-DR-GEO-circles-1-01": ["diameter_from_radius","2×7=14","Circle radius7. Find diameter.","[\"\",[]]","14"],
  "PV2-DR-GEO-circles-1-02": ["circle_circumference_radius","2π×5=10π","Circle radius5 has circumference kπ. Find k.","[\"\",[]]","10"],
  "PV2-DR-GEO-circles-1-03": ["circle_area_radius","π×5²=25π","Circle radius5 has area kπ. Find k.","[\"\",[]]","25"],
  "PV2-DR-GEO-circles-1-04": ["degrees_to_radians","60×π/180=π/3","60° in radians?","[\"\",[\"π/6\",\"π/3\",\"2π/3\",\"3π\"]]","π/3"],
  "PV2-DR-GEO-circles-1-05": ["circle_center_standard_form","Read h=3 and k=−2 from (x−h)²+(y−k)²","Center of (x-3)²+(y+2)²=25?","[\"\",[\"(3,2)\",\"(-3,2)\",\"(3,-2)\",\"(-3,-2)\"]]","(3,-2)"],
  "PV2-DR-GEO-circles-1-06": ["circle_radius_standard_form","r²=25, so r=5","Radius of (x-3)²+(y+2)²=25?","[\"\",[]]","5"],
  "PV2-DR-GEO-circles-1-07": ["arc_length_degree_fraction","72/360×2π×10=4π","Radius10, central angle72°. Arc length=kπ. Find k.","[\"\",[]]","4"],
  "PV2-DR-GEO-circles-1-08": ["inscribed_angle_half_central","100/2=50 degrees","Central angle100° and inscribed angle intercept same arc. Find inscribed angle.","[\"\",[]]","50"],
  "PV2-DR-GEO-circles-1-09": ["radius_tangent_perpendicular","Radius to point of tangency forms a right angle with tangent","Radius to tangent point is:","[\"\",[\"parallel to tangent\",\"perpendicular to tangent\",\"same line\",\"unrelated\"]]","perpendicular to tangent"],
  "PV2-DR-GEO-circles-1-10": ["unit_circle_sine_special_angle","sin(π/3)=√3/2; radicand is 3","On unit circle θ=π/3. Find y-coordinate coefficient in √3/2; enter numerator under the radical.","[\"\",[]]","3"],
  "PV2-DR-GEO-circles-2-01": ["radians_to_degrees","3π/4×180/π=135","Convert 3π/4 radians to degrees.","[\"\",[]]","135"],
  "PV2-DR-GEO-circles-2-02": ["arc_length_radian_formula","6×π/3=2π","Arc formula s=rθ, r=6, θ=π/3. Arc=kπ; find k.","[\"\",[]]","2"],
  "PV2-DR-GEO-circles-2-03": ["sector_area_degree_fraction","90/360×π×6²=9π","Sector radius6, angle90°. Area=kπ; find k.","[\"\",[]]","9"],
  "PV2-DR-GEO-circles-2-04": ["circle_complete_square_radius","(x−3)²+(y+2)²=25; r=5","x²+y²-6x+4y-12=0. Find radius.","[\"\",[]]","5"],
  "PV2-DR-GEO-circles-2-05": ["point_circle_membership","3²+4²=25, equal to r²","Point (3,4) relative to circle x²+y²=25:","[\"\",[\"on\",\"inside\",\"outside\",\"center\"]]","on"],
  "PV2-DR-GEO-circles-2-06": ["tangent_length_pythagorean","Radius and tangent perpendicular; √(13²−5²)=12","Circle radius5. External point is13 from center. Tangent length from point to circle?","[\"\",[]]","12"],
  "PV2-DR-GEO-circles-2-07": ["arc_length_angle_unit","Formula s=rθ uses radians","In s=rθ, θ must be:","[\"\",[\"degrees only\",\"radians\",\"percent\",\"slope\"]]","radians"],
  "PV2-DR-GEO-circles-2-08": ["unit_circle_cosine_special_angle","cos(π/4)=√2/2","Unit circle at θ=π/4 has x-coordinate:","[\"\",[\"1/2\",\"√2/2\",\"√3/2\",\"1\"]]","√2/2"],
  "PV2-DR-GEO-circles-2-09": ["circle_equation_from_center_radius","(x+2)²+(y−3)²=4²","Circle center(-2,3), radius4. Which equation?","[\"\",[\"(x+2)²+(y-3)²=16\",\"(x-2)²+(y+3)²=16\",\"(x+2)²+(y-3)²=4\",\"x²+y²=16\"]]","(x+2)²+(y-3)²=16"],
  "PV2-DR-GEO-circles-2-10": ["circle_complete_square_center","(x+2)²+(y−3)²=25; h+k=−2+3=1","x²+y²+4x-6y-12=0 has center (h,k). Find h+k.","[\"\",[]]","1"],
  "PV2-DR-GEO-lines_angles_triangles-1-01": ["supplementary_angle","180−65=115","Supplementary angles are65° and x°. Find x.","[\"\",[]]","115"],
  "PV2-DR-GEO-lines_angles_triangles-1-02": ["vertical_angle_equality","Opposite vertical angles are congruent","One vertical angle is112°. Find opposite vertical angle.","[\"\",[]]","112"],
  "PV2-DR-GEO-lines_angles_triangles-1-03": ["triangle_angle_sum","180−45−55=80","Triangle angles45°,55°,x°. Find x.","[\"\",[]]","80"],
  "PV2-DR-GEO-lines_angles_triangles-1-04": ["triangle_exterior_angle_sum","40+65=105","A triangle exterior angle has remote interior angles40° and65°. Find exterior angle.","[\"\",[]]","105"],
  "PV2-DR-GEO-lines_angles_triangles-1-05": ["parallel_corresponding_angles","Corresponding angles on parallel lines are equal","With parallel lines, corresponding angles are:","[\"\",[\"equal\",\"always90\",\"supplementary only\",\"unrelated\"]]","equal"],
  "PV2-DR-GEO-lines_angles_triangles-1-06": ["similar_triangle_corresponding_side","Scale 9/3=3; 5×3=15","Similar triangles: corresponding sides3 and9. Smaller other side5. Find larger corresponding side.","[\"\",[]]","15"],
  "PV2-DR-GEO-lines_angles_triangles-1-07": ["similarity_preserves_angles","Similarity preserves corresponding angles","Similarity changes corresponding angles?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-GEO-lines_angles_triangles-1-08": ["triangle_congruence_sas","Two sides and their included angle give SAS","Two sides and included angle equal proves:","[\"\",[\"SSS\",\"SAS\",\"AAA congruence\",\"none\"]]","SAS"],
  "PV2-DR-GEO-lines_angles_triangles-1-09": ["diagram_not_evidence","Appearance alone does not establish equality without given facts or markings","SAT diagram looks isosceles but has no marks saying so. May you assume equal sides?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-GEO-lines_angles_triangles-1-10": ["triangle_angle_ratio","9x=180 gives x=20; largest 4x=80","Triangle angles are 2x,3x,4x. Find largest angle.","[\"\",[]]","80"],
  "PV2-DR-GEO-lines_angles_triangles-2-01": ["parallel_alternate_interior_angles","Alternate interior angles are equal on parallel lines","Alternate interior angle is68° on parallel lines. Find its equal partner.","[\"\",[]]","68"],
  "PV2-DR-GEO-lines_angles_triangles-2-02": ["isosceles_base_angle","Equal base angles each (180−40)/2=70","Isosceles triangle vertex angle40°. Find each base angle.","[\"\",[]]","70"],
  "PV2-DR-GEO-lines_angles_triangles-2-03": ["triangle_exterior_angle_missing_interior","130−50=80","Exterior angle130°, one remote interior50°. Find other remote interior angle.","[\"\",[]]","80"],
  "PV2-DR-GEO-lines_angles_triangles-2-04": ["similar_triangle_perimeter_scale","Perimeter scales linearly: 24×2.5=60","Similar triangles have side scale factor2.5. Smaller perimeter24. Find larger perimeter.","[\"\",[]]","60"],
  "PV2-DR-GEO-lines_angles_triangles-2-05": ["triangle_congruence_sss","Three equal corresponding sides give SSS","Three corresponding sides equal proves:","[\"\",[\"SSS\",\"SAS\",\"AAA\",\"similarity only\"]]","SSS"],
  "PV2-DR-GEO-lines_angles_triangles-2-06": ["triangle_similarity_aaa","Equal angles fix shape but not size","AAA proves:","[\"\",[\"congruence\",\"similarity\",\"perpendicularity\",\"equal side lengths\"]]","similarity"],
  "PV2-DR-GEO-lines_angles_triangles-2-07": ["parallel_same_side_interior_angles","Supplementary: 180−117=63","Same-side interior angles on parallel lines: one is117°. Find the other.","[\"\",[]]","63"],
  "PV2-DR-GEO-lines_angles_triangles-2-08": ["similar_triangle_corresponding_side","Scale 14/4=3.5; 6×3.5=21","Similar triangles have small sides 4,6,8 and the larger side corresponding to 4 equals 14. Find the larger side corresponding to 6.","[\"\",[]]","21"],
  "PV2-DR-GEO-lines_angles_triangles-2-09": ["parallel_line_slope_equality","Nonvertical parallel lines have equal slopes","Nonvertical parallel lines in the coordinate plane have:","[\"\",[\"equal slopes\",\"negative reciprocal slopes\",\"equal intercepts always\",\"slopes product -1\"]]","equal slopes"],
  "PV2-DR-GEO-lines_angles_triangles-2-10": ["length_scale_from_area_ratio","√25=5; 7×5=35","Similar triangles have area ratio25:1. A corresponding small side is7. Find large corresponding side.","[\"\",[]]","35"],
  "PV2-DR-GEO-right_triangles_trigonometry-1-01": ["identify_hypotenuse","Hypotenuse lies opposite right angle","Hypotenuse is always:","[\"\",[\"opposite90°\",\"shortest side\",\"adjacent to every angle\",\"vertical\"]]","opposite90°"],
  "PV2-DR-GEO-right_triangles_trigonometry-1-02": ["pythagorean_hypotenuse","√(3²+4²)=5","Right triangle legs3 and4. Find hypotenuse.","[\"\",[]]","5"],
  "PV2-DR-GEO-right_triangles_trigonometry-1-03": ["sine_opposite_hypotenuse","Opposite/hypotenuse=5/13","Opposite=5,hypotenuse=13. sinθ?","[\"\",[\"5/12\",\"5/13\",\"12/13\",\"13/5\"]]","5/13"],
  "PV2-DR-GEO-right_triangles_trigonometry-1-04": ["special_triangle_45_45_90","Hypotenuse=7√2; coefficient 7","45-45-90 triangle legs7. Hypotenuse=a√2; find a.","[\"\",[]]","7"],
  "PV2-DR-GEO-right_triangles_trigonometry-1-05": ["special_triangle_30_60_90","Hypotenuse=2×4=8","30-60-90 shortest side4. Find hypotenuse.","[\"\",[]]","8"],
  "PV2-DR-GEO-right_triangles_trigonometry-1-06": ["tangent_opposite_adjacent","6/8=0.75","Opposite6, adjacent8. Find tanθ as decimal.","[\"\",[]]","0.75"],
  "PV2-DR-GEO-right_triangles_trigonometry-1-07": ["complementary_trig_identity","sin32°=cos(90−32)°=cos58°","If sin32°=k, which equals k?","[\"\",[\"cos32\",\"cos58\",\"sin58\",\"tan58\"]]","cos58"],
  "PV2-DR-GEO-right_triangles_trigonometry-1-08": ["pythagorean_missing_leg","√(13²−5²)=12","A 13-ft ladder stands5 ft from wall. Find height reached.","[\"\",[]]","12"],
  "PV2-DR-GEO-right_triangles_trigonometry-1-09": ["identify_adjacent_leg","Adjacent leg touches angle but excludes hypotenuse","Adjacent side relative to θ is:","[\"\",[\"side next to θ excluding hypotenuse\",\"hypotenuse always\",\"opposite side\",\"longest leg always\"]]","side next to θ excluding hypotenuse"],
  "PV2-DR-GEO-right_triangles_trigonometry-1-10": ["sine_from_two_legs","Hypotenuse √(6²+8²)=10; sine=6/10=0.6","Right triangle legs6,8; θ opposite side6. Find sinθ as decimal.","[\"\",[]]","0.6"],
  "PV2-DR-GEO-right_triangles_trigonometry-2-01": ["select_pythagorean_method","Right triangle with two known sides: use a²+b²=c²","Right triangle with two sides known, third side needed. First test?","[\"\",[\"Pythagorean\",\"percent change\",\"discriminant\",\"sampling\"]]","Pythagorean"],
  "PV2-DR-GEO-right_triangles_trigonometry-2-02": ["pythagorean_missing_leg","√(10²−6²)=8","Hypotenuse10, one leg6. Find other leg.","[\"\",[]]","8"],
  "PV2-DR-GEO-right_triangles_trigonometry-2-03": ["cosine_adjacent_hypotenuse","Adjacent/hypotenuse=12/13","Adjacent12,hypotenuse13. cosθ?","[\"\",[\"5/13\",\"12/13\",\"12/5\",\"13/12\"]]","12/13"],
  "PV2-DR-GEO-right_triangles_trigonometry-2-04": ["tangent_to_side_ratio","Opposite and adjacent 3 and 4 give hypotenuse √25=5","If tanθ=3/4, use a 3-4-5 triangle. Find hypotenuse ratio number.","[\"\",[]]","5"],
  "PV2-DR-GEO-right_triangles_trigonometry-2-05": ["special_triangle_30_60_90","Hypotenuse=2×6=12","In 30-60-90 triangle shortest side6. Find hypotenuse.","[\"\",[]]","12"],
  "PV2-DR-GEO-right_triangles_trigonometry-2-06": ["pythagorean_right_triangle_condition","Pythagorean theorem applies to right triangles","Pythagorean theorem applies to:","[\"\",[\"every triangle\",\"right triangles\",\"only equilateral\",\"circles\"]]","right triangles"],
  "PV2-DR-GEO-right_triangles_trigonometry-2-07": ["similar_triangles_trig_ratio_invariance","Corresponding sides scale equally, so ratios are unchanged","Similar right triangles have corresponding trig ratios:","[\"\",[\"different\",\"equal\",\"reciprocal only\",\"zero\"]]","equal"],
  "PV2-DR-GEO-right_triangles_trigonometry-2-08": ["tangent_height_from_horizontal_distance","Height=20×0.75=15","Angle of elevation θ has tanθ=.75; horizontal distance20. Find height.","[\"\",[]]","15"],
  "PV2-DR-GEO-right_triangles_trigonometry-2-09": ["complementary_trig_identity","sin(90°−θ)=cosθ","If φ=90°-θ, then sinφ equals:","[\"\",[\"sinθ\",\"cosθ\",\"tanθ\",\"1\"]]","cosθ"],
  "PV2-DR-GEO-right_triangles_trigonometry-2-10": ["complementary_sine_from_side_ratios","Other leg √(13²−5²)=12; sinφ=12/13","In a right triangle sinθ=5/13. Let φ be the other acute angle. Write sinφ as a fraction; enter numerator.","[\"\",[]]","12"],
  "PV2-DR-PSD-observational_studies_experiments-1-01": ["identify_observational_study","No behavior assigned; researchers only observe","Researchers record sleep and grades without assigning behavior.","[\"\",[\"experiment\",\"observational study\",\"random assignment\",\"control treatment\"]]","observational study"],
  "PV2-DR-PSD-observational_studies_experiments-1-02": ["random_assignment_causal_inference","Random assignment helps balance confounders across treatments","Feature most directly supporting causation?","[\"\",[\"random assignment\",\"large graph\",\"high correlation\",\"volunteer survey\"]]","random assignment"],
  "PV2-DR-PSD-observational_studies_experiments-1-03": ["random_sample_association_generalization","Random selection supports population inference, not causal proof","Random sample of city residents shows exercise associated with health. Best claim?","[\"\",[\"exercise definitely causes health\",\"association can be generalized more reasonably\",\"all exercisers healthy\",\"experiment\"]]","association can be generalized more reasonably"],
  "PV2-DR-PSD-observational_studies_experiments-1-04": ["control_group_comparison_baseline","Control supplies comparison for treatment outcome","Main purpose of control group?","[\"\",[\"comparison baseline\",\"guarantee random sample\",\"remove all error\",\"increase correlation\"]]","comparison baseline"],
  "PV2-DR-PSD-observational_studies_experiments-1-05": ["random_sampling_generalization_scope","Sampling frame determines target population for inference","Random sampling mainly answers:","[\"\",[\"who can results generalize to\",\"what caused outcome\",\"how to factor\",\"which graph\"]]","who can results generalize to"],
  "PV2-DR-PSD-observational_studies_experiments-1-06": ["random_assignment_causal_inference","Random assignment strengthens causal inference","Random assignment mainly strengthens:","[\"\",[\"causal inference\",\"representativeness\",\"margin formula\",\"unit conversion\"]]","causal inference"],
  "PV2-DR-PSD-observational_studies_experiments-1-07": ["association_not_causation","Correlation alone cannot exclude confounding","Strong correlation alone proves causation?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-PSD-observational_studies_experiments-1-08": ["causal_inference_limited_population","Random treatment assignment supports causal inference among volunteers; sampling limits generalization","Randomized experiment uses volunteers from one sports club. Strongest conclusion?","[\"\",[\"causal inference may apply to participants; broad generalization limited\",\"applies to all adults\",\"no causal inference\",\"volunteers are random sample\"]]","causal inference may apply to participants; broad generalization limited"],
  "PV2-DR-PSD-observational_studies_experiments-1-09": ["distinguish_assignment_sampling","Assignment allocates treatments; it does not select a representative sample","Random assignment guarantees representative sampling?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-PSD-observational_studies_experiments-1-10": ["random_sample_association_generalization","Random sample supports population association; no assigned treatment","A random sample is observed but no treatment assigned. Which is justified?","[\"\",[\"population association may be estimated\",\"causation is proven\",\"nothing can be generalized\",\"treatment effect proven\"]]","population association may be estimated"],
  "PV2-DR-PSD-observational_studies_experiments-2-01": ["identify_experiment","Assigning treatment distinguishes an experiment from observation","Researchers assign a treatment. Study type?","[\"\",[\"observational\",\"experiment\",\"survey only\",\"census\"]]","experiment"],
  "PV2-DR-PSD-observational_studies_experiments-2-02": ["random_sample_association_generalization","Random selection supports inference about population; no random assignment","Random sample but no random assignment supports:","[\"\",[\"causal claim\",\"population association more than causation\",\"nothing\",\"only arithmetic\"]]","population association more than causation"],
  "PV2-DR-PSD-observational_studies_experiments-2-03": ["causal_inference_limited_population","Volunteers assigned randomly support causal inference but not broad population claims","Volunteers are randomly assigned to treatments. Best statement?","[\"\",[\"causation may be supported for participants, broad generalization limited\",\"generalizes to everyone\",\"no causation\",\"assignment=sample\"]]","causation may be supported for participants, broad generalization limited"],
  "PV2-DR-PSD-observational_studies_experiments-2-04": ["combine_sampling_and_assignment","Random sampling supports generalization; random assignment supports causation","Random sample + random assignment, well-run study, best supports:","[\"\",[\"neither inference\",\"generalization and causation\",\"causation only\",\"graph shape only\"]]","generalization and causation"],
  "PV2-DR-PSD-observational_studies_experiments-2-05": ["identify_confounder","Common cause of explanatory and response variables may distort causal estimate","What is a third variable that may be a common cause of both the explanatory and response variables and distort the estimated causal relationship called?","[\"\",[\"confounder\",\"residual\",\"quartile\",\"tangent\"]]","confounder"],
  "PV2-DR-PSD-observational_studies_experiments-2-06": ["control_group_comparison_baseline","Control supplies comparison baseline","Control group mainly provides:","[\"\",[\"comparison baseline\",\"bigger population\",\"guaranteed generalization\",\"no variability\"]]","comparison baseline"],
  "PV2-DR-PSD-observational_studies_experiments-2-07": ["control_placebo_treatment_effect","Placebo/control helps distinguish treatment effect from background effects","Placebo/control design can help isolate:","[\"\",[\"treatment effect\",\"sample size formula\",\"slope\",\"units\"]]","treatment effect"],
  "PV2-DR-PSD-observational_studies_experiments-2-08": ["association_not_causation","Larger observational sample cannot remove confounding by itself","Huge observational sample proves causation?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-PSD-observational_studies_experiments-2-09": ["identify_observational_study","Past records analyzed without treatment assignment","Researchers analyze past medical records without assigning treatment.","[\"\",[\"observational\",\"randomized experiment\"]]","observational"],
  "PV2-DR-PSD-observational_studies_experiments-2-10": ["combine_sampling_and_assignment","Random district sample plus treatment assignment supports both conclusions","Students are randomly sampled from a school district, then randomly assigned to two study methods. If one group scores higher, strongest supported claim?","[\"\",[\"method may cause improvement and result may generalize to district students\",\"association only\",\"no generalization\",\"random assignment prevents causation\"]]","method may cause improvement and result may generalize to district students"],
  "PV2-DR-PSD-one_variable_statistics-1-01": ["identify_center_measure","Mean measures center","Which measure describes center?","[\"\",[\"mean\",\"range\",\"IQR\",\"standard deviation\"]]","mean"],
  "PV2-DR-PSD-one_variable_statistics-1-02": ["identify_box_plot_quartiles","Box plot displays median and quartiles","Which display directly shows median and quartiles?","[\"\",[\"scatterplot\",\"box plot\",\"pie chart\",\"line graph\"]]","box plot"],
  "PV2-DR-PSD-one_variable_statistics-1-03": ["calculate_arithmetic_mean","(3+5+7+9)/4=6","Find mean of 3,5,7,9.","[\"\",[]]","6"],
  "PV2-DR-PSD-one_variable_statistics-1-04": ["calculate_median_odd","Middle of five ordered values is 8","Find median of 2,4,8,10,20.","[\"\",[]]","8"],
  "PV2-DR-PSD-one_variable_statistics-1-05": ["calculate_range","30−4=26","Find range of 4,5,5,6,30.","[\"\",[]]","26"],
  "PV2-DR-PSD-one_variable_statistics-1-06": ["recover_sum_from_mean","5×12=60","Mean of five numbers is 12. Find their sum.","[\"\",[]]","60"],
  "PV2-DR-PSD-one_variable_statistics-1-07": ["median_outlier_resistance","Median uses rank, less sensitive to extreme magnitudes","Which is more resistant to an extreme outlier?","[\"\",[\"mean\",\"median\",\"standard deviation\",\"range\"]]","median"],
  "PV2-DR-PSD-one_variable_statistics-1-08": ["skew_effect_on_mean","Large right-tail values pull mean right","A long right tail usually pulls the mean:","[\"\",[\"left\",\"right\",\"to zero\",\"nowhere\"]]","right"],
  "PV2-DR-PSD-one_variable_statistics-1-09": ["center_does_not_determine_spread","Equal means do not imply equal deviations","Two data sets have same mean. Must they have same spread?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-PSD-one_variable_statistics-1-10": ["compare_population_standard_deviation","Both means 5; A deviations 1, B deviations 5","Set A={4,6}, set B={0,10}. Which has the larger population standard deviation?","[\"\",[\"A\",\"B\",\"equal\",\"impossible\"]]","B"],
  "PV2-DR-PSD-one_variable_statistics-2-01": ["mean_translation","Adding 10 to each value adds 10 to mean","Add 10 to every value. By how much does mean change?","[\"\",[]]","10"],
  "PV2-DR-PSD-one_variable_statistics-2-02": ["standard_deviation_translation_invariance","Translation leaves all deviations unchanged","Add 10 to every value. By how much does standard deviation change?","[\"\",[]]","0"],
  "PV2-DR-PSD-one_variable_statistics-2-03": ["standard_deviation_scaling","Multiplying all deviations by 2 doubles SD","Multiply every value by 2. By what factor does standard deviation change?","[\"\",[]]","2"],
  "PV2-DR-PSD-one_variable_statistics-2-04": ["compare_outlier_effect_on_center","Extreme high value typically affects mean more than median","Add one huge high outlier. Which usually changes more?","[\"\",[\"median\",\"mean\",\"both exactly same\",\"neither\"]]","mean"],
  "PV2-DR-PSD-one_variable_statistics-2-05": ["calculate_interquartile_range","20−12=8","If Q1=12 and Q3=20, find IQR.","[\"\",[]]","8"],
  "PV2-DR-PSD-one_variable_statistics-2-06": ["interpret_histogram_frequency","Histogram bins group numeric intervals","Histogram bars represent:","[\"\",[\"individual labeled categories only\",\"frequencies in numeric intervals\",\"two-variable points\",\"probabilities only\"]]","frequencies in numeric intervals"],
  "PV2-DR-PSD-one_variable_statistics-2-07": ["center_does_not_determine_iqr","Median does not determine Q1 and Q3","Same median guarantees same IQR?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-PSD-one_variable_statistics-2-08": ["weighted_combined_mean","(20×70+30×80)/50=76","20 students average 70; 30 students average 80. Find combined mean.","[\"\",[]]","76"],
  "PV2-DR-PSD-one_variable_statistics-2-09": ["recover_missing_value_from_mean","60−(10+11+13+14)=12","Five numbers have mean 12. Four are 10,11,13,14. Find fifth.","[\"\",[]]","12"],
  "PV2-DR-PSD-one_variable_statistics-2-10": ["recover_added_value_from_means","6×20−5×18=30","Five values have mean 18. A sixth value is added and new mean is 20. Find added value.","[\"\",[]]","30"],
  "PV2-DR-PSD-percentages-1-01": ["percent_of_quantity_operation","30 percent means multiply by 30/100","“30% of 90” means:","[\"\",[\"add .30\",\"multiply by .30\",\"divide by 30\",\"multiply by 30\"]]","multiply by .30"],
  "PV2-DR-PSD-percentages-1-02": ["percent_increase_multiplier","1+0.15=1.15","Increase by 15% uses multiplier:","[\"\",[\".15\",\".85\",\"1.15\",\"15\"]]","1.15"],
  "PV2-DR-PSD-percentages-1-03": ["calculate_percent_of_quantity","0.3×90=27","Find 30% of 90.","[\"\",[]]","27"],
  "PV2-DR-PSD-percentages-1-04": ["apply_percent_discount","50×0.9=45","A $50 item is discounted 10%. Find sale price.","[\"\",[]]","45"],
  "PV2-DR-PSD-percentages-1-05": ["calculate_relative_percent_increase","(460−400)/400×100=15","A value rises from 400 to 460. Find percent increase.","[\"\",[]]","15"],
  "PV2-DR-PSD-percentages-1-06": ["reverse_percent_discount","96/0.8=120","After a 20% discount, a product costs $96. Find original price.","[\"\",[]]","120"],
  "PV2-DR-PSD-percentages-1-07": ["apply_percent_increase","250×1.08=270","A quantity of 250 increases by 8%. Find new value.","[\"\",[]]","270"],
  "PV2-DR-PSD-percentages-1-08": ["calculate_percent_of_quantity","80×0.075=6","A bill is $80 before 7.5% tax. Find the tax amount.","[\"\",[]]","6"],
  "PV2-DR-PSD-percentages-1-09": ["identify_percent_change_denominator","Compare change to original baseline","Percent change denominator should usually be:","[\"\",[\"new value\",\"old/original value\",\"difference\",\"100\"]]","old/original value"],
  "PV2-DR-PSD-percentages-1-10": ["compound_percentage_increase","1.1²−1=0.21","A value increases 10% twice. Find total percent increase.","[\"\",[]]","21"],
  "PV2-DR-PSD-percentages-2-01": ["reverse_percent_increase","125/1.25=100","After a 25% increase, a value is 125. Find original.","[\"\",[]]","100"],
  "PV2-DR-PSD-percentages-2-02": ["compound_opposite_percentage_changes","100×1.2×0.8=96","Start 100, increase 20%, then decrease 20%. Find final value.","[\"\",[]]","96"],
  "PV2-DR-PSD-percentages-2-03": ["calculate_relative_percent_increase","120/800×100=15","Population rises 800→920. Find percent increase.","[\"\",[]]","15"],
  "PV2-DR-PSD-percentages-2-04": ["compound_opposite_percentage_changes","80×1.25×0.8=80","$80 increased 25%, then discounted 20%. Find final price.","[\"\",[]]","80"],
  "PV2-DR-PSD-percentages-2-05": ["relative_change_vs_percentage_points","(50−40)/40×100=25, not 10 percentage points","A rate rises from 40% to 50%. Find the relative percent increase, not percentage-point increase.","[\"\",[]]","25"],
  "PV2-DR-PSD-percentages-2-06": ["compound_discount_and_tax","0.7×1.1=0.77, 23% lower","Price is discounted 30%, then 10% tax is added. Compared with original, what percent lower is final price?","[\"\",[]]","23"],
  "PV2-DR-PSD-percentages-2-07": ["compound_percentage_increase","1.05³−1=0.157625","A quantity grows 5% for 3 periods. Find total percent increase, to 4 decimal places.","[\"\",[]]","15.7625"],
  "PV2-DR-PSD-percentages-2-08": ["reverse_percent_discount","170/0.85=200","After a 15% decrease, value is 170. Find original.","[\"\",[]]","200"],
  "PV2-DR-PSD-percentages-2-09": ["reverse_relative_comparison","1.25B=100 gives B=80","A is 25% greater than B. If A=100, find B.","[\"\",[]]","80"],
  "PV2-DR-PSD-percentages-2-10": ["solve_compound_inverse_percent","0.8(1+p/100)=1 implies p=25","A price is increased by p%, then discounted 20%, returning exactly to original. Find p.","[\"\",[]]","25"],
  "PV2-DR-PSD-probability_conditional_probability-1-01": ["classical_probability_equal_outcomes","For equally likely outcomes, favorable count over total count","Basic probability is:","[\"\",[\"favorable/total\",\"total/favorable\",\"mean/range\",\"percent change\"]]","favorable/total"],
  "PV2-DR-PSD-probability_conditional_probability-1-02": ["conditional_probability_restricted_space","Condition restricts sample space","Phrase **given that** means:","[\"\",[\"enlarge denominator\",\"restrict sample space\",\"multiply all counts\",\"ignore condition\"]]","restrict sample space"],
  "PV2-DR-PSD-probability_conditional_probability-1-03": ["classical_probability_equal_outcomes","One face of six is 5","Fair die: probability of rolling 5. Enter fraction numerator when denominator is 6.","[\"\",[]]","1"],
  "PV2-DR-PSD-probability_conditional_probability-1-04": ["classical_probability_equal_outcomes","3/(3+7)=0.3","Bag has 3 red, 7 blue. Find probability red as decimal.","[\"\",[]]","0.3"],
  "PV2-DR-PSD-probability_conditional_probability-1-05": ["complement_probability","1−0.35=0.65","If P(A)=0.35, find P(not A).","[\"\",[]]","0.65"],
  "PV2-DR-PSD-probability_conditional_probability-1-06": ["conditional_probability_group_fraction","8 of 20 juniors take physics; 8/20=0.4","20 juniors; 8 take physics. Given junior, find probability of physics as decimal.","[\"\",[]]","0.4"],
  "PV2-DR-PSD-probability_conditional_probability-1-07": ["conditional_probability_restricted_space","Denominator restricted to B, assuming positive probability","For P(A|B), denominator is:","[\"\",[\"all outcomes\",\"outcomes in B\",\"outcomes in A only\",\"1 always\"]]","outcomes in B"],
  "PV2-DR-PSD-probability_conditional_probability-1-08": ["independent_joint_probability","0.4×0.5=0.2","Independent events have P(A)=.4, P(B)=.5. Find P(A and B).","[\"\",[]]","0.2"],
  "PV2-DR-PSD-probability_conditional_probability-1-09": ["distinguish_independence_mutual_exclusion","Independence means unchanged conditional probability; exclusion means no joint occurrence","Independent and mutually exclusive mean the same thing?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-PSD-probability_conditional_probability-1-10": ["conditional_probability_group_fraction","15/24=5/8; numerator 5","Of 24 Spanish students, 15 play on a team. Given Spanish, find probability team as a fraction in simplest form; enter numerator.","[\"\",[]]","5"],
  "PV2-DR-PSD-probability_conditional_probability-2-01": ["marginal_probability_from_subgroups","(15+5)/40=0.5","40 students total. 24 study Spanish; 15 of those play on a team. Of the 16 non-Spanish students, 5 play on a team. Find P(team) as decimal.","[\"\",[]]","0.5"],
  "PV2-DR-PSD-probability_conditional_probability-2-02": ["conditional_probability_restricted_space","Condition Spanish restricts denominator to 24","40 students total. 24 study Spanish; 15 of those play on a team. Of the 16 non-Spanish students, 5 play on a team. Find P(team | Spanish). Enter denominator of the unsimplified fraction.","[\"\",[]]","24"],
  "PV2-DR-PSD-probability_conditional_probability-2-03": ["reverse_conditional_probability","15 of 20 team members study Spanish; 0.75","40 students total. 24 study Spanish; 15 of those play on a team. Of the 16 non-Spanish students, 5 play on a team. Find P(Spanish | team) as decimal.","[\"\",[]]","0.75"],
  "PV2-DR-PSD-probability_conditional_probability-2-04": ["distinguish_reversed_conditionals","15/24 differs from 15/20","40 students total. 24 study Spanish; 15 of those play on a team. Of the 16 non-Spanish students, 5 play on a team. Are P(team|Spanish) and P(Spanish|team) necessarily equal?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-PSD-probability_conditional_probability-2-05": ["independent_joint_probability","0.6×0.3=0.18","Independent events have P(A)=.6, P(B)=.3. Find P(A and B).","[\"\",[]]","0.18"],
  "PV2-DR-PSD-probability_conditional_probability-2-06": ["mutually_exclusive_union_probability","No overlap; add 0.4+0.2=0.6","Mutually exclusive events have P(A)=.4, P(B)=.2. Find P(A or B).","[\"\",[]]","0.6"],
  "PV2-DR-PSD-probability_conditional_probability-2-07": ["complement_probability","1−0.72=0.28","If P(A)=.72, find P(not A).","[\"\",[]]","0.28"],
  "PV2-DR-PSD-probability_conditional_probability-2-08": ["dependent_draw_without_replacement","3/5×2/4=0.3","Bag has 3 red,2 blue. Without replacement, find P(red then red) as decimal.","[\"\",[]]","0.3"],
  "PV2-DR-PSD-probability_conditional_probability-2-09": ["recognize_without_replacement_dependence","First draw changes composition and probabilities","Draws without replacement are generally:","[\"\",[\"independent\",\"dependent\"]]","dependent"],
  "PV2-DR-PSD-probability_conditional_probability-2-10": ["test_independence_from_joint","0.5×0.4=0.2 equals joint probability","P(A)=.5, P(B)=.4, P(A and B)=.2. Are A and B independent?","[\"\",[\"yes\",\"no\"]]","yes"],
  "PV2-DR-PSD-ratios_rates_units-1-01": ["interpret_unit_rate","Quantity per one unit","A unit rate answers:","[\"\",[\"total only\",\"how much per 1 unit\",\"percent only\",\"median\"]]","how much per 1 unit"],
  "PV2-DR-PSD-ratios_rates_units-1-02": ["recognize_rate_different_units","Kilometers per hour compares distance and time","Which is a rate?","[\"\",[\"3:2 red:blue\",\"60 km/h\",\"4/5 students\",\"7:7\"]]","60 km/h"],
  "PV2-DR-PSD-ratios_rates_units-1-03": ["compute_unit_price","15/5=3 dollars per notebook","5 notebooks cost $15. Find dollars per notebook.","[\"\",[]]","3"],
  "PV2-DR-PSD-ratios_rates_units-1-04": ["compute_speed","24/3=8 km/h","A runner covers 24 km in 3 h. Find km/h.","[\"\",[]]","8"],
  "PV2-DR-PSD-ratios_rates_units-1-05": ["scale_part_to_part_ratio","Flour scale 12/3=4, sugar 2×4=8","Flour:sugar=3:2. If flour=12 cups, find sugar cups.","[\"\",[]]","8"],
  "PV2-DR-PSD-ratios_rates_units-1-06": ["convert_time_units","2.5×60=150 minutes","Convert 2.5 hours to minutes.","[\"\",[]]","150"],
  "PV2-DR-PSD-ratios_rates_units-1-07": ["find_direct_proportionality_constant","k=18/4=4.5","y is directly proportional to x, and y=18 when x=4. Find k in y=kx.","[\"\",[]]","4.5"],
  "PV2-DR-PSD-ratios_rates_units-1-08": ["interpret_speed_formula","Distance divided by elapsed time is speed","distance ÷ time gives:","[\"\",[\"area\",\"speed\",\"volume\",\"percent\"]]","speed"],
  "PV2-DR-PSD-ratios_rates_units-1-09": ["identify_direct_proportionality","5x+8 has nonzero intercept, not y=kx","Which is NOT directly proportional?","[\"\",[\"y=5x\",\"y=0.2x\",\"y=5x+8\",\"y=x/3\"]]","y=5x+8"],
  "PV2-DR-PSD-ratios_rates_units-1-10": ["map_scale_distance","6.5×8=52 km","Map scale 1 cm : 8 km. A map distance is 6.5 cm. Find actual km.","[\"\",[]]","52"],
  "PV2-DR-PSD-ratios_rates_units-2-01": ["calculate_distance_from_speed_time","60×2.5=150 km","A car travels 60 km/h for 2.5 h. Find distance in km.","[\"\",[]]","150"],
  "PV2-DR-PSD-ratios_rates_units-2-02": ["convert_speed_units","72×1000/3600=20 m/s","Convert 72 km/h to m/s.","[\"\",[]]","20"],
  "PV2-DR-PSD-ratios_rates_units-2-03": ["similarity_area_scale","Area scales as square of length factor; 3²=9","A similarity scale factor is 3. By what factor does area change?","[\"\",[]]","9"],
  "PV2-DR-PSD-ratios_rates_units-2-04": ["scale_proportional_quantity","300/5×8=480 g","A recipe uses 300 g for 5 servings. At same rate, grams for 8 servings?","[\"\",[]]","480"],
  "PV2-DR-PSD-ratios_rates_units-2-05": ["compare_unit_prices","A=12/3=4; B=18/5=3.6","Pack A: $12 for 3 items. Pack B: $18 for 5. Cheaper per item?","[\"\",[\"A\",\"B\",\"equal\",\"cannot tell\"]]","B"],
  "PV2-DR-PSD-ratios_rates_units-2-06": ["reciprocal_rate_units","30 miles/gallon corresponds to 1/30 gallon/mile","Fuel efficiency is 30 miles/gallon. Which reciprocal is gallons/mile?","[\"\",[\"30\",\"1/30\",\"3\",\"1/3\"]]","1/30"],
  "PV2-DR-PSD-ratios_rates_units-2-07": ["evaluate_direct_proportionality","7.5×12=90","y=7.5x. Find y when x=12.","[\"\",[]]","90"],
  "PV2-DR-PSD-ratios_rates_units-2-08": ["convert_time_units","2.5×24=60 hours","Convert 2.5 days to hours.","[\"\",[]]","60"],
  "PV2-DR-PSD-ratios_rates_units-2-09": ["calculate_density","540/60=9 g/cm³","Density = mass/volume. A sample has mass 540 g and volume 60 cm³. Find density.","[\"\",[]]","9"],
  "PV2-DR-PSD-ratios_rates_units-2-10": ["multi_step_rate_cost","180/6=30 mpg; 300/30=10 gallons; 10×3.8=38","A car travels 180 miles on 6 gallons. At same rate, fuel costs $3.80/gallon. Find fuel cost for 300 miles.","[\"\",[]]","38"],
  "PV2-DR-PSD-sampling_margin_of_error-1-01": ["identify_target_population","Target includes all students at the school","Study estimates average height of all students at a school. Population?","[\"\",[\"surveyed students\",\"all students at school\",\"tallest students\",\"all city residents\"]]","all students at school"],
  "PV2-DR-PSD-sampling_margin_of_error-1-02": ["random_sample_generalization","Random sample from target population supports inference","Best way to support generalization?","[\"\",[\"random sample from target population\",\"volunteers only\",\"largest club\",\"top scorers\"]]","random sample from target population"],
  "PV2-DR-PSD-sampling_margin_of_error-1-03": ["margin_interval_lower_endpoint","62−3=59","Estimate 62% with margin ±3 points. Find lower endpoint.","[\"\",[]]","59"],
  "PV2-DR-PSD-sampling_margin_of_error-1-04": ["margin_interval_upper_endpoint","54+4=58","Estimate 54% with margin ±4 points. Find upper endpoint.","[\"\",[]]","58"],
  "PV2-DR-PSD-sampling_margin_of_error-1-05": ["sample_size_precision","Larger comparable random sample usually reduces sampling error","Larger random sample usually gives:","[\"\",[\"larger margin\",\"smaller margin\",\"more bias automatically\",\"causation\"]]","smaller margin"],
  "PV2-DR-PSD-sampling_margin_of_error-1-06": ["bias_not_fixed_by_sample_size","Large biased sample can remain unrepresentative","A huge but biased sample is automatically representative?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-PSD-sampling_margin_of_error-1-07": ["random_sample_generalization","Random selection supports generalization","Random selection mainly helps:","[\"\",[\"causation\",\"generalization\",\"factoring\",\"graphing\"]]","generalization"],
  "PV2-DR-PSD-sampling_margin_of_error-1-08": ["interpret_margin_of_error","Margin quantifies sampling uncertainty around estimate","Margin of error is best viewed as:","[\"\",[\"number of dishonest respondents\",\"uncertainty around estimate\",\"exact population error\",\"sample size\"]]","uncertainty around estimate"],
  "PV2-DR-PSD-sampling_margin_of_error-1-09": ["sample_size_precision","Comparable sample of 1000 usually more precise than 100","Sample A n=100, sample B n=1000, same random method. Which usually more precise?","[\"\",[\"A\",\"B\",\"equal\",\"neither\"]]","B"],
  "PV2-DR-PSD-sampling_margin_of_error-1-10": ["check_value_in_margin_interval","48±5 spans 43 to 53, including 51","48% ±5 points. Which value is consistent?","[\"\",[\"39\",\"42\",\"51\",\"56\"]]","51"],
  "PV2-DR-PSD-sampling_margin_of_error-2-01": ["identify_selection_bias","Gym-only selection may systematically omit other students","Surveying only students leaving the gym is mainly a risk of:","[\"\",[\"selection bias\",\"random assignment\",\"causation\",\"arithmetic\"]]","selection bias"],
  "PV2-DR-PSD-sampling_margin_of_error-2-02": ["sample_size_precision","Comparable sample of 800 generally has smaller margin than 200","Same random method: n=200 vs n=800. Which generally has smaller margin of error?","[\"\",[\"200\",\"800\",\"equal\",\"cannot say anything\"]]","800"],
  "PV2-DR-PSD-sampling_margin_of_error-2-03": ["margin_interval_width","2×4=8 percentage points","Estimate 55% ±4 points. Find interval width in percentage points.","[\"\",[]]","8"],
  "PV2-DR-PSD-sampling_margin_of_error-2-04": ["sample_size_square_root_relationship","Typical margin scales approximately as 1/√n, not 1/n","Doubling sample size always exactly halves margin of error?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-PSD-sampling_margin_of_error-2-05": ["identify_nonresponse_bias","Refusers may differ systematically from respondents","Many selected people refuse to answer. Potential issue?","[\"\",[\"nonresponse bias\",\"random assignment\",\"factor theorem\",\"residual\"]]","nonresponse bias"],
  "PV2-DR-PSD-sampling_margin_of_error-2-06": ["identify_sampling_frame_limitation","Only grade 12 sampled, not other grades","Random sample only from grade 12 can justify claims about all grades?","[\"\",[\"yes automatically\",\"no, target frame is limited\"]]","no, target frame is limited"],
  "PV2-DR-PSD-sampling_margin_of_error-2-07": ["random_sample_generalization","Random sampling supports population inference","Random sample mainly supports:","[\"\",[\"causation\",\"generalization\",\"tangent lines\",\"factoring\"]]","generalization"],
  "PV2-DR-PSD-sampling_margin_of_error-2-08": ["check_value_in_margin_interval","52±3 spans 49 to 55, containing 50","Is 50% consistent with 52% ±3 points?","[\"\",[\"yes\",\"no\"]]","yes"],
  "PV2-DR-PSD-sampling_margin_of_error-2-09": ["interpret_margin_of_error","Margin quantifies estimate uncertainty, not incorrect answers","Margin ±5 percentage points means 5% of respondents answered incorrectly?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-PSD-sampling_margin_of_error-2-10": ["sample_size_precision","1600 generally yields higher precision than 400 with comparable design","Two well-designed random surveys use same population/method; n=400 vs n=1600. Which estimate is generally more precise?","[\"\",[\"n=400\",\"n=1600\",\"always identical\",\"precision unrelated to n\"]]","n=1600"],
  "PV2-DR-PSD-two_variable_data_scatterplots-1-01": ["identify_positive_association","As x increases y tends to increase","Points rise left-to-right. Association?","[\"\",[\"positive\",\"negative\",\"none\",\"causal\"]]","positive"],
  "PV2-DR-PSD-two_variable_data_scatterplots-1-02": ["recognize_quadratic_graph_shape","U shape suggests quadratic candidate; not proof","Clear U-shape suggests:","[\"\",[\"linear\",\"quadratic\",\"constant\",\"random\"]]","quadratic"],
  "PV2-DR-PSD-two_variable_data_scatterplots-1-03": ["evaluate_regression_prediction","3×5+10=25","For model y=3x+10, find predicted y at x=5.","[\"\",[]]","25"],
  "PV2-DR-PSD-two_variable_data_scatterplots-1-04": ["recognize_exponential_constant_percentage","Equal x steps and fixed nonzero proportional changes suggest exponential","Positive y-values change by the same nonzero percentage at equal x-steps. Which model does this suggest?","[\"\",[\"linear\",\"exponential\",\"constant\",\"absolute\"]]","exponential"],
  "PV2-DR-PSD-two_variable_data_scatterplots-1-05": ["calculate_residual","86−89=−3","Model predicts 89; observed value is 86. Find residual.","[\"\",[]]","-3"],
  "PV2-DR-PSD-two_variable_data_scatterplots-1-06": ["interpret_positive_residual","Observed exceeds predicted, so point lies above model","Positive residual means point is:","[\"\",[\"above model\",\"below model\",\"on x-axis\",\"causal\"]]","above model"],
  "PV2-DR-PSD-two_variable_data_scatterplots-1-07": ["interpret_unstructured_residuals","Random scatter around zero is consistent with adequate fit","Random residuals around 0 generally support:","[\"\",[\"model may be reasonable\",\"model is certainly causal\",\"all predictions exact\",\"no association\"]]","model may be reasonable"],
  "PV2-DR-PSD-two_variable_data_scatterplots-1-08": ["interpret_regression_slope_units","Predicted score rises 4.5 per additional study hour","y=4.5x+62 models score vs hours studied. What does 4.5 represent?","[\"\",[\"predicted score at 0 hours\",\"predicted score increase per hour\",\"residual\",\"sample size\"]]","predicted score increase per hour"],
  "PV2-DR-PSD-two_variable_data_scatterplots-1-09": ["association_not_causation","Strong association alone cannot establish causal effect","Strong association proves causation?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-PSD-two_variable_data_scatterplots-1-10": ["calculate_residual","Predicted 12−0.8×5=8; residual 10−8=2","Model y=12-0.8x; at x=5 observed y=10. Find residual.","[\"\",[]]","2"],
  "PV2-DR-PSD-two_variable_data_scatterplots-2-01": ["identify_negative_association","As x increases y tends to decrease","Points fall left-to-right. Association?","[\"\",[\"positive\",\"negative\",\"none\",\"causal\"]]","negative"],
  "PV2-DR-PSD-two_variable_data_scatterplots-2-02": ["calculate_residual","26−30=−4","Residual = observed 26 - predicted 30. Find residual.","[\"\",[]]","-4"],
  "PV2-DR-PSD-two_variable_data_scatterplots-2-03": ["identify_extrapolation","Prediction outside observed x range is extrapolation","Prediction far outside observed x-range is:","[\"\",[\"interpolation\",\"extrapolation\",\"residual\",\"random assignment\"]]","extrapolation"],
  "PV2-DR-PSD-two_variable_data_scatterplots-2-04": ["recognize_linear_constant_difference","Equal x steps and fixed nonzero y differences imply linear pattern","At equal x-steps, the first differences of y are equal and nonzero. Which model does this suggest?","[\"\",[\"linear\",\"exponential\",\"quadratic\",\"random\"]]","linear"],
  "PV2-DR-PSD-two_variable_data_scatterplots-2-05": ["recognize_exponential_constant_ratio","Positive outputs with fixed ratio not 1 at equal steps suggest exponential","At equal x-steps, positive y-values have a constant ratio between consecutive outputs, different from 1. Which model does this suggest?","[\"\",[\"linear\",\"exponential\",\"constant\",\"box plot\"]]","exponential"],
  "PV2-DR-PSD-two_variable_data_scatterplots-2-06": ["interpret_structured_residuals","Curved residuals indicate unmodeled structure in linear fit","Residual plot shows clear curved pattern around 0. Best conclusion?","[\"\",[\"linear model may miss structure\",\"perfect linear fit\",\"causation\",\"sample is random\"]]","linear model may miss structure"],
  "PV2-DR-PSD-two_variable_data_scatterplots-2-07": ["compare_correlation_magnitude","Strength depends on absolute correlation; magnitude 0.9 is larger among choices","Which correlation is stronger?","[\"\",[\"-0.9\",\"-0.3\",\"equal\",\"sign determines strength\"]]","-0.9"],
  "PV2-DR-PSD-two_variable_data_scatterplots-2-08": ["interpret_regression_slope_units","Predicted y changes by 2.4 for each unit increase in x","In y=2.4x+15, slope 2.4 means:","[\"\",[\"predicted y at x=0\",\"predicted y change per +1 x\",\"residual\",\"correlation\"]]","predicted y change per +1 x"],
  "PV2-DR-PSD-two_variable_data_scatterplots-2-09": ["extrapolation_uncertainty","Unobserved range may not follow fitted relationship","Extrapolation is generally:","[\"\",[\"always safer than interpolation\",\"more uncertain because it leaves observed range\",\"exact\",\"causal\"]]","more uncertain because it leaves observed range"],
  "PV2-DR-PSD-two_variable_data_scatterplots-2-10": ["compare_absolute_prediction_errors","Linear error magnitude 3; exponential error magnitude 1","At x=4, observed y=50. Linear model predicts47; exponential predicts51. Which fits this point more closely?","[\"\",[\"linear\",\"exponential\",\"equal\",\"impossible\"]]","exponential"],
  "PV2-DR-ADV-radicals_and_radical_equations-2-01": ["radical_equation_nonnegative_rhs","Principal square root is nonnegative; x−1≥0 gives x≥1 before squaring.","Best first move in √(2x+5)=x-1?","[\"\",[\"require x ≥ 1\",\"factor denominator\",\"take log\",\"find slope\"]]","require x ≥ 1"],
  "PV2-DR-ADV-absolute_value-1-01": ["absolute_value_magnitude","Distance of −8 from 0 is 8","Find |-8|.","[\"\",[]]","8"],
  "PV2-DR-ADV-absolute_value-1-02": ["absolute_value_distance_center","Expression x−3 measures distance from 3","|x-3| represents distance from:","[\"\",[\"-3\",\"0\",\"3\",\"x\"]]","3"],
  "PV2-DR-ADV-absolute_value-1-03": ["solve_absolute_value_two_branches","x=3±5; positive root 8","Solve |x-3|=5. Enter the positive solution.","[\"\",[]]","8"],
  "PV2-DR-ADV-absolute_value-1-04": ["solve_absolute_value_affine_larger_root","2x−5=±9; x=7 or −2","Solve |2x-5|=9. Enter the larger solution.","[\"\",[]]","7"],
  "PV2-DR-ADV-absolute_value-1-05": ["absolute_value_vertex_horizontal","x−4=0 at x=4","Find the x-coordinate of the vertex of y=|x-4|+2.","[\"\",[]]","4"],
  "PV2-DR-ADV-absolute_value-1-06": ["absolute_value_strict_inside_interval","Distance from zero below 6 means −6<x<6","|x|<6 is:","[\"\",[\"x<6\",\"x>-6\",\"-6<x<6\",\"x<-6 or x>6\"]]","-6<x<6"],
  "PV2-DR-ADV-absolute_value-1-07": ["absolute_value_strict_outside_interval","Distance above 4 means x<−4 or x>4","|x|>4 is:","[\"\",[\"-4<x<4\",\"x<-4 or x>4\",\"x>4\",\"x<4\"]]","x<-4 or x>4"],
  "PV2-DR-ADV-absolute_value-1-08": ["absolute_value_negative_rhs_impossible","Absolute value cannot be negative","How many solutions does |x+2|=-3 have?","[\"\",[\"0\",\"1\",\"2\",\"infinitely many\"]]","0"],
  "PV2-DR-ADV-absolute_value-1-09": ["absolute_value_symmetric_root_sum","Roots 2±7 sum to 4","|x-2|=7. Find the sum of both solutions.","[\"\",[]]","4"],
  "PV2-DR-ADV-absolute_value-1-10": ["solve_absolute_value_affine_larger_root","3x+1=±10; larger root 3","Solve |3x+1|=10. Enter the larger solution.","[\"\",[]]","3"],
  "PV2-DR-ADV-absolute_value-2-01": ["absolute_value_distance_model","Distance from a equals d","Best mental model for |x-a|=d?","[\"\",[\"slope\",\"distance\",\"area\",\"probability\"]]","distance"],
  "PV2-DR-ADV-absolute_value-2-02": ["solve_absolute_value_affine_larger_root","3x+1=±10; x=3 or −11/3","Solve |3x+1|=10. Enter the larger solution.","[\"\",[]]","3"],
  "PV2-DR-ADV-absolute_value-2-03": ["absolute_value_closed_interval_endpoint","−6≤2x−4≤6 gives −1≤x≤5","Solve |2x-4|≤6. Enter the greatest possible x.","[\"\",[]]","5"],
  "PV2-DR-ADV-absolute_value-2-04": ["absolute_value_strict_outside_interval","x+2<−5 or x+2>5 gives x<−7 or x>3","|x+2|>5 means:","[\"\",[\"-7<x<3\",\"x<-7 or x>3\",\"x>7\",\"x<3\"]]","x<-7 or x>3"],
  "PV2-DR-ADV-absolute_value-2-05": ["absolute_value_reflected_maximum","−2 times nonnegative quantity is at most zero; max 4","What is the maximum value of y=-2|x+1|+4?","[\"\",[]]","4"],
  "PV2-DR-ADV-absolute_value-2-06": ["absolute_value_vertex_coordinates","x+4=0 at −4; y=−3","Vertex of y=|x+4|-3?","[\"\",[\"(4,-3)\",\"(-4,-3)\",\"(-4,3)\",\"(4,3)\"]]","(-4,-3)"],
  "PV2-DR-ADV-absolute_value-2-07": ["absolute_value_center_from_symmetric_roots","Midpoint (1+9)/2=5","|x-a|=4 has solutions 1 and 9. Find a.","[\"\",[]]","5"],
  "PV2-DR-ADV-absolute_value-2-08": ["absolute_value_tolerance_interval","20±3 gives closed interval 17 to 23","“Temperature is within 3° of 20°” means:","[\"\",[\"T≥23\",\"17≤T≤23\",\"T≤17\",\"T=20\"]]","17≤T≤23"],
  "PV2-DR-ADV-absolute_value-2-09": ["absolute_value_equal_magnitudes","2x+3=±(x−1); roots −4 and −2/3","Solve |2x+3|=|x-1|. Enter the larger solution.","[\"\",[]]","-2/3"],
  "PV2-DR-ADV-absolute_value-2-10": ["absolute_value_count_integer_interval","−1≤x≤5 includes seven integers","How many integer solutions satisfy |x-2|≤3?","[\"\",[]]","7"],
  "PV2-DR-ADV-equivalent_expressions-1-01": ["recognize_difference_of_squares","x²−4² is a difference of squares","x²-16 is which pattern?","[\"\",[\"perfect square\",\"difference of squares\",\"linear\",\"rational\"]]","difference of squares"],
  "PV2-DR-ADV-equivalent_expressions-1-02": ["select_factored_form_for_zeros","Each linear factor can be set to zero","Which form is usually best for reading zeros?","[\"\",[\"expanded\",\"factored\",\"decimal\",\"table only\"]]","factored"],
  "PV2-DR-ADV-equivalent_expressions-1-03": ["distribute_collect_constant","4x+12−2x=2x+12","Simplify 4(x+3)-2x. Enter the constant term.","[\"\",[]]","12"],
  "PV2-DR-ADV-equivalent_expressions-1-04": ["extract_common_factor","6x+12=6(x+2)","In 6x+12=6(x+k), find k.","[\"\",[]]","2"],
  "PV2-DR-ADV-equivalent_expressions-1-05": ["factor_difference_of_squares","x²−3²=(x−3)(x+3)","Factor x²-9.","[\"\",[\"(x-3)²\",\"(x-3)(x+3)\",\"(x-9)(x+1)\",\"prime\"]]","(x-3)(x+3)"],
  "PV2-DR-ADV-equivalent_expressions-1-06": ["perfect_square_match_shift","Middle coefficient 2a=10, a=5","If x²+10x+25=(x+a)², find a.","[\"\",[]]","5"],
  "PV2-DR-ADV-equivalent_expressions-1-07": ["same_base_exponent_product","Add exponents 2+3=5","Simplify x²·x³ to x^n. Find n.","[\"\",[]]","5"],
  "PV2-DR-ADV-equivalent_expressions-1-08": ["expand_rectangle_area","(x+2)(x+5)=x²+7x+10","A rectangle has sides x+2 and x+5. Which expression is its area?","[\"\",[\"x²+7x+10\",\"2x+7\",\"x²+10\",\"x²+3x+10\"]]","x²+7x+10"],
  "PV2-DR-ADV-equivalent_expressions-1-09": ["binomial_square_cross_term","(a+b)(a+b)=a²+2ab+b²","Which is correct?","[\"\",[\"(a+b)²=a²+b²\",\"(a+b)²=a²+2ab+b²\",\"(a+b)²=2a²+2b²\",\"(a+b)²=a²+ab+b²\"]]","(a+b)²=a²+2ab+b²"],
  "PV2-DR-ADV-equivalent_expressions-1-10": ["perfect_square_match_shift","2a=14 and a²=49, a=7","(x+a)²=x²+14x+49. Find positive a.","[\"\",[]]","7"],
  "PV2-DR-ADV-equivalent_expressions-2-01": ["factor_before_rational_cancellation","Factor numerator into (x−5)(x+5)","To simplify (x²-25)/(x-5), what should you do first?","[\"\",[\"add 25\",\"factor numerator\",\"cancel x\",\"square denominator\"]]","factor numerator"],
  "PV2-DR-ADV-equivalent_expressions-2-02": ["binomial_product_coefficient_sum","Middle term is (p+q)x, so p+q=11","In (x+p)(x+q)=x²+11x+24, what does p+q equal?","[\"\",[\"24\",\"11\",\"35\",\"1\"]]","11"],
  "PV2-DR-ADV-equivalent_expressions-2-03": ["extract_common_factor","2x²+10x=2x(x+5)","2x²+10x=2x(x+k). Find k.","[\"\",[]]","5"],
  "PV2-DR-ADV-equivalent_expressions-2-04": ["cancel_common_factor_preserve_domain","Factor numerator and cancel x−5 for x≠5, leaving x+5","Simplify (x²-25)/(x-5) for x≠5. Enter the constant added to x.","[\"\",[]]","5"],
  "PV2-DR-ADV-equivalent_expressions-2-05": ["binomial_square_linear_coefficient","4x²−12x+9 gives coefficient −12","Expand (2x-3)². Find the coefficient of x.","[\"\",[]]","-12"],
  "PV2-DR-ADV-equivalent_expressions-2-06": ["distinguish_factor_from_addend","x+4 is a sum, not a product with factor x","Can x be canceled in (x+4)/x?","[\"\",[\"yes\",\"no, numerator is a sum\",\"yes if x>0\",\"only in Desmos\"]]","no, numerator is a sum"],
  "PV2-DR-ADV-equivalent_expressions-2-07": ["preserve_original_domain","Original denominator vanishes at 5","After simplifying (x²-25)/(x-5) to x+5, which restriction remains?","[\"\",[\"x≠-5\",\"x≠0\",\"x≠5\",\"none\"]]","x≠5"],
  "PV2-DR-ADV-equivalent_expressions-2-08": ["perfect_square_match_linear_coefficient","(x+4)²=x²+8x+16","x²+kx+16=(x+4)². Find k.","[\"\",[]]","8"],
  "PV2-DR-ADV-equivalent_expressions-2-09": ["perfect_square_match_shift","(2x−a)²=4x²−4ax+a²; a=3","4x²-12x+9=(2x-a)². Find positive a.","[\"\",[]]","3"],
  "PV2-DR-ADV-equivalent_expressions-2-10": ["expand_match_multiple_coefficients","3(x+2)²=3x²+12x+12; 3+12=15","ax²+bx+12=3(x+2)(x+2). Find a+b.","[\"\",[]]","15"],
  "PV2-DR-ADV-exponential_functions-1-01": ["percent_growth_to_factor","1+0.06=1.06","A quantity increases by 6% each year. Growth factor?","[\"\",[\".06\",\".94\",\"1.06\",\"1.6\"]]","1.06"],
  "PV2-DR-ADV-exponential_functions-1-02": ["percent_decay_to_factor","1−0.20=0.8","A quantity decreases by 20% each period. Factor?","[\"\",[\".2\",\".8\",\"1.2\",\"20\"]]",".8"],
  "PV2-DR-ADV-exponential_functions-1-03": ["exponential_initial_value","Exponent zero gives 300×1","For P(t)=300(1.08)^t, find P(0).","[\"\",[]]","300"],
  "PV2-DR-ADV-exponential_functions-1-04": ["factor_to_growth_percent","(1.08−1)×100=8","What percent growth rate is represented by factor 1.08?","[\"\",[]]","8"],
  "PV2-DR-ADV-exponential_functions-1-05": ["recognize_constant_percentage_change","Loss of 15% each year multiplies by 0.85","Which is exponential?","[\"\",[\"+5 liters/min\",\"+$20/hour\",\"loses 15% value/year\",\"$4 + $2/mile\"]]","loses 15% value/year"],
  "PV2-DR-ADV-exponential_functions-1-06": ["one_period_growth","1000×1.10=1100","$1000 grows by 10% for one period. Find the new value.","[\"\",[]]","1100"],
  "PV2-DR-ADV-exponential_functions-1-07": ["compound_growth_multiple_periods","800×1.25²=1250","800 bacteria grow by 25% each hour. Find the population after 2 hours.","[\"\",[]]","1250"],
  "PV2-DR-ADV-exponential_functions-1-08": ["compound_decay_multiple_periods","500×0.9²=405","Find 500(0.9)^2.","[\"\",[]]","405"],
  "PV2-DR-ADV-exponential_functions-1-09": ["factor_to_growth_percent","1.12−1=0.12, growth 12%","Factor 1.12 means:","[\"\",[\"+112%\",\"+12%\",\"-12%\",\"+1.2%\"]]","+12%"],
  "PV2-DR-ADV-exponential_functions-1-10": ["interpret_scaled_exponent_period","Increasing t by 3 multiplies P by 1.5, growth 50%","P(t)=1200(1.5)^(t/3). By what percent does P increase every 3 time units?","[\"\",[]]","50"],
  "PV2-DR-ADV-exponential_functions-2-01": ["recognize_constant_ratio_model","For equally spaced inputs, positive constant ratio suggests exponential","A table has constant ratio between outputs. Test first:","[\"\",[\"linear\",\"exponential\",\"quadratic\",\"absolute\"]]","exponential"],
  "PV2-DR-ADV-exponential_functions-2-02": ["common_growth_factor","120/100=144/120=1.2","Outputs 100,120,144 correspond to consecutive inputs. Find the common growth factor.","[\"\",[]]","1.2"],
  "PV2-DR-ADV-exponential_functions-2-03": ["compound_growth_multiple_periods","400×1.05²=441","400 grows 5% per period for 2 periods. Find the final value.","[\"\",[]]","441"],
  "PV2-DR-ADV-exponential_functions-2-04": ["reverse_percentage_growth","240/1.2=200","After a 20% increase, a value is 240. Find the original value.","[\"\",[]]","200"],
  "PV2-DR-ADV-exponential_functions-2-05": ["evaluate_scaled_decay_exponent","1600×0.5²=400","P(t)=1600(0.5)^(t/4). Find P(8).","[\"\",[]]","400"],
  "PV2-DR-ADV-exponential_functions-2-06": ["compound_opposite_percentage_changes","1.1×0.9=0.99, net −1%","A value increases 10% then decreases 10%. What percent net change occurs?","[\"\",[]]","-1%"],
  "PV2-DR-ADV-exponential_functions-2-07": ["compare_linear_exponential_models","E(2)=144, L(2)=140, difference 4","Compare L(x)=100+20x and E(x)=100(1.2)^x at x=2. Find E(2)-L(2).","[\"\",[]]","4"],
  "PV2-DR-ADV-exponential_functions-2-08": ["solve_exponential_common_base","32=2⁵, x=5","Solve 2^x=32.","[\"\",[]]","5"],
  "PV2-DR-ADV-exponential_functions-2-09": ["percent_decay_to_factor","1−0.15=0.85","Annual depreciation 15% uses factor:","[\"\",[\".15\",\".85\",\"1.15\",\"15\"]]",".85"],
  "PV2-DR-ADV-exponential_functions-2-10": ["convert_multi_period_growth_factor","Square root of 1.44 is 1.2; growth 20%","P(t)=500(1.44)^(t/2). By what percent does P increase per 1 time unit?","[\"\",[]]","20"],
  "PV2-DR-ADV-nonlinear_equations_systems-1-01": ["quadratic_square_root_count","x=±3 are two distinct real roots","How many real solutions does x²=9 have?","[\"\",[\"0\",\"1\",\"2\",\"3\"]]","2"],
  "PV2-DR-ADV-nonlinear_equations_systems-1-02": ["solve_exponential_common_base","27=3³, x=3","Solve 3^x=27.","[\"\",[]]","3"],
  "PV2-DR-ADV-nonlinear_equations_systems-1-03": ["intersect_parabola_horizontal","x²=4 gives ±2","Graphs y=x² and y=4 intersect at x-values:","[\"\",[\"0\",\"2 only\",\"±2\",\"±4\"]]","±2"],
  "PV2-DR-ADV-nonlinear_equations_systems-1-04": ["intersect_line_parabola_positive_root","x²−x−2=0 gives x=2 or −1","For y=x+1 and y=x²-1, find the positive x-coordinate of an intersection.","[\"\",[]]","2"],
  "PV2-DR-ADV-nonlinear_equations_systems-1-05": ["tangent_discriminant_zero","A genuine quadratic with one distinct real root has D=0","A line and parabola intersect exactly once. The resulting quadratic must have:","[\"\",[\"D<0\",\"D=0\",\"D>0\",\"a=0\"]]","D=0"],
  "PV2-DR-ADV-nonlinear_equations_systems-1-06": ["radical_equation_workflow","Isolate radical, square, verify original equation","Radical equation best workflow?","[\"\",[\"isolate→square→check\",\"divide by x always\",\"factor first always\",\"ignore domain\"]]","isolate→square→check"],
  "PV2-DR-ADV-nonlinear_equations_systems-1-07": ["rational_equation_domain_first","Exclude denominator zeros before solving","Rational equation first requires:","[\"\",[\"restrictions\",\"square root\",\"vertex\",\"unit conversion\"]]","restrictions"],
  "PV2-DR-ADV-nonlinear_equations_systems-1-08": ["select_exponential_common_base","32=2⁵; compare exponents","For 2^x=32, fastest manual method is:","[\"\",[\"common base\",\"quadratic formula\",\"elimination\",\"slope\"]]","common base"],
  "PV2-DR-ADV-nonlinear_equations_systems-1-09": ["verify_nonlinear_system_solution","A common point must satisfy both original equations","A point solving a nonlinear system must:","[\"\",[\"satisfy one equation\",\"satisfy both equations\",\"have positive x\",\"lie on x-axis\"]]","satisfy both equations"],
  "PV2-DR-ADV-nonlinear_equations_systems-1-10": ["intersection_root_sum_vieta","x²−2x−3=0, root sum 2","For y=x² and y=2x+3, find the sum of the x-coordinates of intersections.","[\"\",[]]","2"],
  "PV2-DR-ADV-nonlinear_equations_systems-2-01": ["select_graphical_intersection_method","Graph both equations and read common points; verify required precision","For an ugly nonlinear system with both equations easily graphed, fastest valid SAT tool may be:","[\"\",[\"Desmos intersections\",\"long division\",\"unit conversion\",\"mean\"]]","Desmos intersections"],
  "PV2-DR-ADV-nonlinear_equations_systems-2-02": ["solve_quadratic_larger_root","x²−2x−8=(x−4)(x+2); larger 4","Solve x²=2x+8. Enter the larger solution.","[\"\",[]]","4"],
  "PV2-DR-ADV-nonlinear_equations_systems-2-03": ["tangent_parameter_discriminant","x²−2x−k=0, D=4+4k=0, k=−1","Line y=2x+k is tangent to y=x². Find k.","[\"\",[]]","-1"],
  "PV2-DR-ADV-nonlinear_equations_systems-2-04": ["radical_equation_check_extraneous","x²−x−6=0 gives 3,−2; only 3 is nonnegative","Solve √(x+6)=x.","[\"\",[]]","3"],
  "PV2-DR-ADV-nonlinear_equations_systems-2-05": ["solve_rational_equation_cross_multiply","x+3=2x, x=3, not excluded","Solve 1/x=2/(x+3).","[\"\",[]]","3"],
  "PV2-DR-ADV-nonlinear_equations_systems-2-06": ["verify_radical_original_equation","Squaring can introduce roots; substitute into original","After solving a radical equation by squaring, final step?","[\"\",[\"graph only\",\"check candidates in original\",\"round all answers\",\"add roots\"]]","check candidates in original"],
  "PV2-DR-ADV-nonlinear_equations_systems-2-07": ["intersect_parabola_horizontal_count","x²≥0 cannot equal −1","How many real intersections do y=x² and y=-1 have?","[\"\",[\"0\",\"1\",\"2\",\"∞\"]]","0"],
  "PV2-DR-ADV-nonlinear_equations_systems-2-08": ["intersection_output_sum_vieta","x²−x−6=0 has roots 3,−2; y values 5,0 sum 5","Systems y=x+2 and y=x²-4 have two intersections. Find the sum of their y-coordinates.","[\"\",[]]","5"],
  "PV2-DR-ADV-nonlinear_equations_systems-2-09": ["tangent_parameter_discriminant","x²−4x−k=0, D=16+4k=0, k=−4","y=x² and y=4x+k intersect exactly once. Find k.","[\"\",[]]","-4"],
  "PV2-DR-ADV-nonlinear_equations_systems-2-10": ["horizontal_tangent_vertex_value","(x−3)²+4 has minimum 4","y=x²-6x+13 and y=k intersect exactly once. Find k.","[\"\",[]]","4"],
  "PV2-DR-ADV-nonlinear_functions-1-01": ["recognize_nonlinear_quadratic","x²+1 has nonconstant slope","Which is nonlinear?","[\"\",[\"y=3x+2\",\"y=-5x\",\"y=x²+1\",\"y=7\"]]","y=x²+1"],
  "PV2-DR-ADV-nonlinear_functions-1-02": ["recognize_exponential_family","Variable x is in exponent","y=3(1.2)^x belongs to which family?","[\"\",[\"linear\",\"exponential\",\"rational\",\"absolute\"]]","exponential"],
  "PV2-DR-ADV-nonlinear_functions-1-03": ["recognize_rational_family","1/x is a quotient of polynomials","y=1/x is:","[\"\",[\"rational\",\"quadratic\",\"radical\",\"linear\"]]","rational"],
  "PV2-DR-ADV-nonlinear_functions-1-04": ["evaluate_quadratic_function","3²+4=13","If f(x)=x²+4, find f(3).","[\"\",[]]","13"],
  "PV2-DR-ADV-nonlinear_functions-1-05": ["quadratic_graph_translation","x−4 shifts right 4; +1 shifts up 1","y=(x-4)²+1 shifts y=x²:","[\"\",[\"left4 up1\",\"right4 up1\",\"right1 up4\",\"left1 down4\"]]","right4 up1"],
  "PV2-DR-ADV-nonlinear_functions-1-06": ["exponential_initial_value","10×1.2⁰=10","Find the initial value of 10(1.2)^x.","[\"\",[]]","10"],
  "PV2-DR-ADV-nonlinear_functions-1-07": ["recognize_absolute_value_graph","Absolute value has a V-shaped parent graph","Which family has a basic V-shaped graph?","[\"\",[\"absolute value\",\"radical\",\"exponential\",\"rational\"]]","absolute value"],
  "PV2-DR-ADV-nonlinear_functions-1-08": ["radical_domain_lower_endpoint","x−2≥0 gives x≥2","Find the least x in the domain of √(x-2).","[\"\",[]]","2"],
  "PV2-DR-ADV-nonlinear_functions-1-09": ["horizontal_translation_input_sign","f(x−3) moves graph right 3","f(x-3) shifts the graph:","[\"\",[\"left3\",\"right3\",\"up3\",\"down3\"]]","right3"],
  "PV2-DR-ADV-nonlinear_functions-1-10": ["quadratic_scale_from_point","15=4a+7, a=2","f(x)=a(x-2)²+7 passes through (4,15). Find a.","[\"\",[]]","2"],
  "PV2-DR-ADV-nonlinear_functions-2-01": ["recognize_constant_ratio_model","At equal input steps, positive constant ratio suggests exponential","A table has constant ratio, not constant difference. Best family?","[\"\",[\"linear\",\"exponential\",\"quadratic\",\"absolute\"]]","exponential"],
  "PV2-DR-ADV-nonlinear_functions-2-02": ["recognize_quadratic_graph_shape","A U-shaped graph suggests an upward-opening quadratic, not proof","A clear U-shaped graph suggests:","[\"\",[\"quadratic\",\"linear\",\"exponential\",\"rational only\"]]","quadratic"],
  "PV2-DR-ADV-nonlinear_functions-2-03": ["rational_domain_excluded_value","x−5=0 at 5","For y=1/(x-5), which x is excluded?","[\"\",[]]","5"],
  "PV2-DR-ADV-nonlinear_functions-2-04": ["radical_graph_translation","x+3 shifts left 3; −2 shifts down 2","y=√(x+3)-2 shifts y=√x:","[\"\",[\"right3 up2\",\"left3 down2\",\"left2 down3\",\"right3 down2\"]]","left3 down2"],
  "PV2-DR-ADV-nonlinear_functions-2-05": ["quadratic_vertex_minimum","Square nonnegative, minimum at x=1 is 4","Find the minimum value of y=(x-1)²+4.","[\"\",[]]","4"],
  "PV2-DR-ADV-nonlinear_functions-2-06": ["quadratic_negative_leading_vertex_maximum","Negative scale makes parabola open downward","If a<0 in a(x-h)²+k, the vertex is generally:","[\"\",[\"minimum\",\"maximum\",\"x-intercept\",\"undefined\"]]","maximum"],
  "PV2-DR-ADV-nonlinear_functions-2-07": ["exponential_initial_value_symbolic","1.3⁰=1, so f(0)=a","For f(x)=a(1.3)^x, express f(0) in terms of a. Enter coefficient multiplying a.","[\"\",[]]","1"],
  "PV2-DR-ADV-nonlinear_functions-2-08": ["recognize_constant_percentage_change","Constant relative change means multiplication by fixed factor","Constant percentage change suggests:","[\"\",[\"linear\",\"exponential\",\"absolute\",\"radical\"]]","exponential"],
  "PV2-DR-ADV-nonlinear_functions-2-09": ["transform_point_vertical_coordinate","Corresponding point is (1+2,3+5)=(3,8)","If point (1,3) lies on y=f(x), what is the y-coordinate of the corresponding point after transformation g(x)=f(x-2)+5?","[\"\",[]]","8"],
  "PV2-DR-ADV-nonlinear_functions-2-10": ["absolute_value_scale_from_point","10=2a+2 gives a=4","y=a|x-3|+2 passes through (5,10). Find a.","[\"\",[]]","4"],
  "PV2-DR-ADV-polynomial_functions-1-01": ["polynomial_degree_highest_exponent","Highest nonzero power is 5","What is the degree of 4x^5-2x²+7?","[\"\",[]]","5"],
  "PV2-DR-ADV-polynomial_functions-1-02": ["polynomial_leading_coefficient","Coefficient of highest power x⁴ is −3","What is the leading coefficient of -3x^4+x-8?","[\"\",[]]","-3"],
  "PV2-DR-ADV-polynomial_functions-1-03": ["factor_theorem_evaluate_root","Factor x−3 implies f(3)=0","If (x-3) is a factor of f(x), find f(3).","[\"\",[]]","0"],
  "PV2-DR-ADV-polynomial_functions-1-04": ["factor_quadratic_integer_roots","x²−7x+12=(x−3)(x−4)","Which is a factor of x²-7x+12?","[\"\",[\"x+3\",\"x-3\",\"x+4\",\"x-12\"]]","x-3"],
  "PV2-DR-ADV-polynomial_functions-1-05": ["remainder_theorem_evaluation","f(2)=8−4+5=9","For f(x)=x³-2x+5, find the remainder when divided by (x-2).","[\"\",[]]","9"],
  "PV2-DR-ADV-polynomial_functions-1-06": ["root_to_linear_factor","Root −4 gives x−(−4)=x+4","Root -4 corresponds to which factor?","[\"\",[\"x-4\",\"x+4\",\"4x+1\",\"x²-4\"]]","x+4"],
  "PV2-DR-ADV-polynomial_functions-1-07": ["binomial_product_coefficient_sum","2+5=7","In (x+2)(x+5)=x²+kx+10, find k.","[\"\",[]]","7"],
  "PV2-DR-ADV-polynomial_functions-1-08": ["factor_polynomial_by_grouping","x²(x−4)−(x−4)=(x−4)(x²−1)","Which factor appears in x³-4x²-x+4?","[\"\",[\"x-4\",\"x-2\",\"x+4\",\"none\"]]","x-4"],
  "PV2-DR-ADV-polynomial_functions-1-09": ["polynomial_product_degree","2+3=5","What is the degree of x²·x³?","[\"\",[]]","5"],
  "PV2-DR-ADV-polynomial_functions-1-10": ["evaluate_polynomial_at_input","64−96+44−6=6","For f(x)=x³-6x²+11x-6, find f(4).","[\"\",[]]","6"],
  "PV2-DR-ADV-polynomial_functions-2-01": ["factor_theorem_test","x−2 divides f exactly when f(2)=0","To test whether (x-2) is a factor, fastest step?","[\"\",[\"expand everything\",\"compute f(2)\",\"graph y=x\",\"differentiate\"]]","compute f(2)"],
  "PV2-DR-ADV-polynomial_functions-2-02": ["factor_theorem_unknown_coefficient","4+2k−6=0 gives k=1","(x-2) is a factor of x²+kx-6. Find k.","[\"\",[]]","1"],
  "PV2-DR-ADV-polynomial_functions-2-03": ["remainder_theorem_evaluation","2×27−3+4=55","Find the remainder when 2x³-x+4 is divided by (x-3).","[\"\",[]]","55"],
  "PV2-DR-ADV-polynomial_functions-2-04": ["monic_cubic_constant_from_roots","(x+2)(x−3)(x−5) has constant 2×(−3)×(−5)=30","A monic cubic has roots -2,3,5. Find its constant term.","[\"\",[]]","30"],
  "PV2-DR-ADV-polynomial_functions-2-05": ["monic_cubic_second_coefficient","Negative root sum −(1+4−2)=−3","A monic cubic has roots 1,4,-2. Find the coefficient of x².","[\"\",[]]","-3"],
  "PV2-DR-ADV-polynomial_functions-2-06": ["root_to_linear_factor","Root −4 yields x+4","Root -4 corresponds to:","[\"\",[\"x-4\",\"x+4\",\"4x-1\",\"x²+4\"]]","x+4"],
  "PV2-DR-ADV-polynomial_functions-2-07": ["polynomial_product_degree","Nonzero leading terms multiply; degree 2+3=5","What is the degree of the product of a degree-2 and degree-3 polynomial?","[\"\",[]]","5"],
  "PV2-DR-ADV-polynomial_functions-2-08": ["count_distinct_polynomial_roots","Roots 1 and −3; multiplicity two does not add a distinct root","f(x)=(x-1)²(x+3). How many distinct real roots are shown?","[\"\",[]]","2"],
  "PV2-DR-ADV-polynomial_functions-2-09": ["remainder_theorem_reverse","Remainder upon division by x−1 equals f(1)=7","The remainder when f(x) is divided by (x-1) is 7. Find f(1).","[\"\",[]]","7"],
  "PV2-DR-ADV-polynomial_functions-2-10": ["monic_cubic_coefficients_from_roots","(x+1)(x+2)(x+3)=x³+6x²+11x+6; sum 17","p(x)=x³+ax²+bx+6 has roots -1,-2,-3. Find a+b.","[\"\",[]]","17"],
  "PV2-DR-ADV-quadratics-1-01": ["select_factored_form_for_roots","Each factor becomes zero at its root","Which form shows roots most directly?","[\"\",[\"ax²+bx+c\",\"a(x-r1)(x-r2)\",\"a(x-h)²+k\",\"table\"]]","a(x-r1)(x-r2)"],
  "PV2-DR-ADV-quadratics-1-02": ["read_quadratic_vertex","Vertex form gives (2,5)","What is the vertex of y=(x-2)²+5?","[\"\",[\"(-2,5)\",\"(2,5)\",\"(2,-5)\",\"(-2,-5)\"]]","(2,5)"],
  "PV2-DR-ADV-quadratics-1-03": ["factor_quadratic_larger_root","(x−3)(x−4)=0; larger 4","Find the larger root of x²-7x+12=0.","[\"\",[]]","4"],
  "PV2-DR-ADV-quadratics-1-04": ["quadratic_axis_of_symmetry","−b/(2a)=−6/2=−3","Find the axis of symmetry of y=x²+6x+1.","[\"\",[]]","-3"],
  "PV2-DR-ADV-quadratics-1-05": ["discriminant_negative_no_real_roots","D=16−28=−12, no real roots","How many real solutions does x²-4x+7=0 have?","[\"\",[\"0\",\"1\",\"2\",\"infinitely many\"]]","0"],
  "PV2-DR-ADV-quadratics-1-06": ["quadratic_vertex_maximum","−2(x+1)²≤0; maximum 8","What is the maximum value of y=-2(x+1)²+8?","[\"\",[]]","8"],
  "PV2-DR-ADV-quadratics-1-07": ["quadratic_root_product","4×5=20","The roots of x²-9x+20=0 are 4 and 5. Find their product.","[\"\",[]]","20"],
  "PV2-DR-ADV-quadratics-1-08": ["quadratic_vertex_time","−20/(2×−5)=2","h(t)=-5t²+20t+1. At what time is maximum height reached?","[\"\",[]]","2"],
  "PV2-DR-ADV-quadratics-1-09": ["solve_square_equation","x²=25 implies x=±5","Solve x²=25.","[\"\",[\"5 only\",\"-5 only\",\"±5\",\"25\"]]","±5"],
  "PV2-DR-ADV-quadratics-1-10": ["quadratic_scale_from_factored_point","16=a(−2)(−8)=16a, a=1","f(x)=a(x-2)(x-8) passes through (0,16). Find a.","[\"\",[]]","1"],
  "PV2-DR-ADV-quadratics-2-01": ["select_square_root_method","x²=49 can be solved directly by taking both square roots","Fastest method for x²=49?","[\"\",[\"quadratic formula\",\"square root\",\"graph only\",\"complete square\"]]","square root"],
  "PV2-DR-ADV-quadratics-2-02": ["solve_perfect_square_equation","(x−5)²=0 gives 5","Solve x²-10x+25=0.","[\"\",[]]","5"],
  "PV2-DR-ADV-quadratics-2-03": ["discriminant_zero_parameter","36−4k=0 gives k=9","For what k does x²+6x+k=0 have exactly one real root?","[\"\",[]]","9"],
  "PV2-DR-ADV-quadratics-2-04": ["quadratic_minimum_from_standard_form","Vertex x=2; 2×4−8×2+3=−5","Find the minimum value of y=2x²-8x+3.","[\"\",[]]","-5"],
  "PV2-DR-ADV-quadratics-2-05": ["complete_square_constant","x²−6x+13=(x−3)²+4","Rewrite x²-6x+13=(x-3)²+k. Find k.","[\"\",[]]","4"],
  "PV2-DR-ADV-quadratics-2-06": ["read_quadratic_vertex","x+4=x−(−4), y shift −7","Vertex of y=(x+4)²-7?","[\"\",[\"(4,-7)\",\"(-4,-7)\",\"(-4,7)\",\"(4,7)\"]]","(-4,-7)"],
  "PV2-DR-ADV-quadratics-2-07": ["intersect_line_parabola_larger_root","x²−6x+5=(x−1)(x−5); larger 5","Graphs y=x² and y=6x-5 intersect at two x-values. Find the larger one.","[\"\",[]]","5"],
  "PV2-DR-ADV-quadratics-2-08": ["monic_quadratic_linear_coefficient","−(3+7)=−10","A monic quadratic has roots 3 and 7. Find the coefficient of x.","[\"\",[]]","-10"],
  "PV2-DR-ADV-quadratics-2-09": ["quadratic_area_positive_root","x(x+3)=40, (x+8)(x−5)=0; positive 5","A rectangle has side lengths x and x+3 and area 40. Find positive x.","[\"\",[]]","5"],
  "PV2-DR-ADV-quadratics-2-10": ["horizontal_tangent_vertex_value","(x−3)²+4 has minimum 4","The horizontal line y=k touches y=x²-6x+13 at exactly one point. Find k.","[\"\",[]]","4"],
  "PV2-DR-ADV-radicals_and_radical_equations-1-01": ["simplify_square_root_factor","50=25×2; √50=5√2","Simplify √50.","[\"\",[\"5√2\",\"10√5\",\"25√2\",\"50\"]]","5√2"],
  "PV2-DR-ADV-radicals_and_radical_equations-1-02": ["square_root_fractional_exponent","For real domain x≥0, x^(1/2)=√x","x^(1/2) equals:","[\"\",[\"x/2\",\"√x\",\"x²\",\"2x\"]]","√x"],
  "PV2-DR-ADV-radicals_and_radical_equations-1-03": ["cube_root_rational_exponent","Cube root of x² equals x^(2/3) under real-root convention","∛(x²) equals:","[\"\",[\"x^(2/3)\",\"x^(3/2)\",\"x^6\",\"x²/3\"]]","x^(2/3)"],
  "PV2-DR-ADV-radicals_and_radical_equations-1-04": ["solve_isolated_radical_constant","x+1=25, x=24","Solve √(x+1)=5.","[\"\",[]]","24"],
  "PV2-DR-ADV-radicals_and_radical_equations-1-05": ["radical_equation_check_extraneous","x²−2x−3=0 gives 3,−1; only 3 satisfies original","Solve √(2x+3)=x for the valid real solution.","[\"\",[]]","3"],
  "PV2-DR-ADV-radicals_and_radical_equations-1-06": ["radical_domain_lower_endpoint","x−4≥0 gives x≥4","What is the least x in the domain of √(x-4)?","[\"\",[]]","4"],
  "PV2-DR-ADV-radicals_and_radical_equations-1-07": ["simplify_square_root_factor","72=36×2, coefficient 6","Simplify √72 = a√2. Find a.","[\"\",[]]","6"],
  "PV2-DR-ADV-radicals_and_radical_equations-1-08": ["reject_root_sum_distribution","√(a+b) generally differs from √a+√b; e.g. a=b=1","Which is generally false?","[\"\",[\"√(ab)=√a√b for suitable nonnegative values\",\"√(a+b)=√a+√b\",\"(√a)²=a for a≥0\",\"a^(1/2)=√a\"]]","√(a+b)=√a+√b"],
  "PV2-DR-ADV-radicals_and_radical_equations-1-09": ["solve_isolated_radical_constant","Square both sides, x=49","Solve √x=7.","[\"\",[]]","49"],
  "PV2-DR-ADV-radicals_and_radical_equations-1-10": ["radical_equation_check_extraneous","x≥1; x+5=(x−1)² gives x=4,−1; only 4 valid","Solve √(x+5)=x-1.","[\"\",[]]","4"],
  "PV2-DR-ADV-radicals_and_radical_equations-2-02": ["solve_isolated_radical_constant","3x+1=16, x=5","Solve √(3x+1)=4.","[\"\",[]]","5"],
  "PV2-DR-ADV-radicals_and_radical_equations-2-03": ["radical_equation_check_extraneous","x²−x−6=0 gives 3,−2; only 3 valid","Solve √(x+6)=x for the valid real solution.","[\"\",[]]","3"],
  "PV2-DR-ADV-radicals_and_radical_equations-2-04": ["evaluate_rational_exponent","Fourth root of 16 is 2; 2³=8","Evaluate 16^(3/4).","[\"\",[]]","8"],
  "PV2-DR-ADV-radicals_and_radical_equations-2-05": ["simplify_radical_with_variable_domain","√(18x²)=3√2 times |x|; x≥0 gives coefficient 3","Assuming x≥0, simplify √(18x²)=a x√2. Find a.","[\"\",[]]","3"],
  "PV2-DR-ADV-radicals_and_radical_equations-2-06": ["recognize_squaring_extraneous_roots","Squaring is not reversible without sign and original checks","Squaring both sides can create:","[\"\",[\"new valid domain always\",\"extraneous solutions\",\"linear slope\",\"unit error only\"]]","extraneous solutions"],
  "PV2-DR-ADV-radicals_and_radical_equations-2-07": ["solve_isolated_radical_constant","2x−1=25, x=13","Solve √(2x-1)=5.","[\"\",[]]","13"],
  "PV2-DR-ADV-radicals_and_radical_equations-2-08": ["solve_isolated_radical_constant","x+2=16, x=14","Solve √(x+2)=4.","[\"\",[]]","14"],
  "PV2-DR-ADV-radicals_and_radical_equations-2-09": ["radical_equation_check_extraneous","x≥3; x+9=(x−3)² gives x=7 or 0; only 7 valid","Solve √(x+9)=x-3.","[\"\",[]]","7"],
  "PV2-DR-ADV-radicals_and_radical_equations-2-10": ["radical_equation_check_extraneous","−1≤x≤5; x+1=(5−x)² gives x=3 or 8; only 3 valid","Solve √(x+1)=5-x.","[\"\",[]]","3"],
  "PV2-DR-ADV-rational_expressions_equations-1-01": ["rational_domain_excluded_value","x−7=0 at x=7","For what x is 5/(x-7) undefined?","[\"\",[]]","7"],
  "PV2-DR-ADV-rational_expressions_equations-1-02": ["rational_domain_factor_denominator","x²−9=(x−3)(x+3); positive exclusion 3","List the positive excluded value for (x+1)/(x²-9).","[\"\",[]]","3"],
  "PV2-DR-ADV-rational_expressions_equations-1-03": ["cancel_common_factor_preserve_domain","Factor numerator; x+4 remains for x≠4","Simplify (x²-16)/(x-4) for x≠4. Enter the constant added to x.","[\"\",[]]","4"],
  "PV2-DR-ADV-rational_expressions_equations-1-04": ["solve_rational_equation_cross_multiply","2×9=6x gives x=3","Solve 2/x=6/9.","[\"\",[]]","3"],
  "PV2-DR-ADV-rational_expressions_equations-1-05": ["least_common_denominator","Distinct linear factors x and x+2 multiply","LCD of 1/x and 1/(x+2)?","[\"\",[\"2x\",\"x+2\",\"x(x+2)\",\"x²+2\"]]","x(x+2)"],
  "PV2-DR-ADV-rational_expressions_equations-1-06": ["solve_rational_equation_cross_multiply","x+1=2(x−2) gives x=5","Solve (x+1)/(x-2)=2.","[\"\",[]]","5"],
  "PV2-DR-ADV-rational_expressions_equations-1-07": ["distinguish_factor_from_addend","Cancel only common nonzero multiplicative factors","Which can be canceled?","[\"\",[\"terms across x+2\",\"common factors\",\"anything equal-looking\",\"additions\"]]","common factors"],
  "PV2-DR-ADV-rational_expressions_equations-1-08": ["solve_rational_equation_cross_multiply","3(x+2)=6(x−1) gives x=4","Solve 3/(x-1)=6/(x+2).","[\"\",[]]","4"],
  "PV2-DR-ADV-rational_expressions_equations-1-09": ["preserve_original_domain","x=5 still makes original denominator zero","After simplifying (x²-25)/(x-5) to x+5, is x=5 allowed?","[\"\",[\"yes\",\"no\"]]","no"],
  "PV2-DR-ADV-rational_expressions_equations-1-10": ["rational_domain_factor_denominator","Denominator (x−3)(x+2) excludes 3 and −2","(x²-9)/(x²-x-6) simplifies, but one positive x remains excluded. Find it.","[\"\",[]]","3"],
  "PV2-DR-ADV-rational_expressions_equations-2-01": ["rational_equation_domain_first","Identify original denominator zeros before transformations","First step before solving a rational equation?","[\"\",[\"find restrictions\",\"square both sides\",\"differentiate\",\"ignore denominators\"]]","find restrictions"],
  "PV2-DR-ADV-rational_expressions_equations-2-02": ["solve_rational_equation_isolate_reciprocal","1/x=1/2, x=2","Solve 1/x + 1/2 = 1.","[\"\",[]]","2"],
  "PV2-DR-ADV-rational_expressions_equations-2-03": ["solve_rational_equation_cross_multiply","2(x+2)=x−1, x=−5","Solve 2/(x-1)=1/(x+2).","[\"\",[]]","-5"],
  "PV2-DR-ADV-rational_expressions_equations-2-04": ["solve_rational_equation_cross_multiply","x+3=3x−9, x=6","Solve (x+3)/(x-3)=3.","[\"\",[]]","6"],
  "PV2-DR-ADV-rational_expressions_equations-2-05": ["divide_rational_expressions","1/x × x/2=1/2 for x≠0","Simplify (1/x)/(2/x) for x≠0. Enter the result.","[\"\",[]]","1/2"],
  "PV2-DR-ADV-rational_expressions_equations-2-06": ["preserve_original_domain","At x=2 original denominator is zero, even if simplified form has value","What is (x²-4)/(x-2) at x=2?","[\"\",[\"4\",\"0\",\"undefined\",\"2\"]]","undefined"],
  "PV2-DR-ADV-rational_expressions_equations-2-07": ["rational_domain_excluded_value","x−k=0 at x=k","In 1/(x-k), which x is excluded?","[\"\",[\"0\",\"1\",\"k\",\"-k\"]]","k"],
  "PV2-DR-ADV-rational_expressions_equations-2-08": ["solve_rational_equation_cross_multiply","x=4(x−1), 3x=4, x=4/3","Solve x/(x-1)=4.","[\"\",[]]","4/3"],
  "PV2-DR-ADV-rational_expressions_equations-2-09": ["rational_domain_count_excluded_values","(x−2)(x−3) gives two distinct exclusions","How many excluded values does (x+1)/(x²-5x+6) have?","[\"\",[]]","2"],
  "PV2-DR-ADV-rational_expressions_equations-2-10": ["cancel_common_factor_solve_with_domain","For x≠3, x+3=8 gives x=5","Solve (x²-9)/(x-3)=8, respecting the original domain.","[\"\",[]]","5"],
  "PV2-DR-ALG-linear_equations-1-01": ["recognize_variable_both_sides","Only 5x+8=2x+29 has x on both sides","Which equation has the variable on both sides?","[\"\",[\"4x+3=19\",\"7-2x=15\",\"5x+8=2x+29\",\"3(x-2)=21\"]]","5x+8=2x+29"],
  "PV2-DR-ALG-linear_equations-1-02": ["recognize_inconsistent_equation","4x+8=4x+9 gives 8=9","After simplifying 4(x+2)=4x+9, which outcome should you expect?","[\"\",[\"one solution\",\"no solution\",\"infinitely many solutions\",\"x=1\"]]","no solution"],
  "PV2-DR-ALG-linear_equations-1-03": ["solve_two_step_linear","4x=16, x=4","Solve 4x+3=19.","[\"\",[]]","4"],
  "PV2-DR-ALG-linear_equations-1-04": ["solve_negative_coefficient","−2x=8, x=−4","Solve 7-2x=15.","[\"\",[]]","-4"],
  "PV2-DR-ALG-linear_equations-1-05": ["solve_factored_linear","x−2=7, x=9","Solve 3(x-2)=21.","[\"\",[]]","9"],
  "PV2-DR-ALG-linear_equations-1-06": ["solve_fractional_linear","x+3=20, x=17","Solve (x+3)/4=5.","[\"\",[]]","17"],
  "PV2-DR-ALG-linear_equations-1-07": ["solve_both_sides_distributive","6x−2=4x+10, 2x=12","Solve 2(3x-1)=4x+10.","[\"\",[]]","6"],
  "PV2-DR-ALG-linear_equations-1-08": ["model_fixed_plus_rate","22+6m=88, m=11","A service charges $22 initially plus $6 per month. The total bill is $88. How many months were charged?","[\"\",[]]","11"],
  "PV2-DR-ALG-linear_equations-1-09": ["recognize_inconsistent_equation","Cancel 4x; 8=9 is impossible","What is the solution set of 4(x+2)=4x+9?","[\"\",[\"x=1/4\",\"x=1\",\"no solution\",\"infinitely many solutions\"]]","no solution"],
  "PV2-DR-ALG-linear_equations-1-10": ["parameter_from_known_solution","3(k+1)−5=13, k=5","The equation (k+1)x-5=13 has solution x=3. What is k?","[\"\",[]]","5"],
  "PV2-DR-ALG-linear_equations-2-01": ["select_divide_first","Divide by 3 to get x+4=9","What is the most efficient first step for 3(x+4)=27?","[\"\",[\"expand\",\"divide both sides by 3\",\"subtract 27\",\"graph in Desmos\"]]","divide both sides by 3"],
  "PV2-DR-ALG-linear_equations-2-02": ["identity_match_coefficients_constants","Identity requires matching x coefficients and constants","To make a(x+2)=4x+8 true for infinitely many x, what must be matched first?","[\"\",[\"only constants\",\"coefficients and constants\",\"x-intercepts\",\"slope only\"]]","coefficients and constants"],
  "PV2-DR-ALG-linear_equations-2-03": ["solve_both_sides_distributive","10x−11=3x+31, 7x=42","Solve 5(2x-3)+4=3x+31.","[\"\",[]]","6"],
  "PV2-DR-ALG-linear_equations-2-04": ["solve_fractional_linear","x−3=15, x=18","Solve (2/3)(x-3)=10.","[\"\",[]]","18"],
  "PV2-DR-ALG-linear_equations-2-05": ["solve_decimal_linear","0.4x=2.4, x=6","Solve 0.4x+1.2=3.6.","[\"\",[]]","6"],
  "PV2-DR-ALG-linear_equations-2-06": ["recognize_identity","Both sides expand to 6x−12","How many solutions does 6(x-2)=6x-12 have?","[\"\",[\"0\",\"1\",\"2\",\"infinitely many\"]]","infinitely many"],
  "PV2-DR-ALG-linear_equations-2-07": ["recognize_inconsistent_equation","Multiply by 2; −5=1 impossible","How many solutions does (x-5)/2=(x+1)/2 have?","[\"\",[\"0\",\"1\",\"2\",\"infinitely many\"]]","0"],
  "PV2-DR-ALG-linear_equations-2-08": ["model_fixed_plus_rate","15+4.5v=55.5, v=9","A club charges a $15 registration fee and $4.50 per visit. A member paid $55.50. How many visits were made?","[\"\",[]]","9"],
  "PV2-DR-ALG-linear_equations-2-09": ["identity_find_parameters","a−2=5 and b=7, so a+b=14","The equation (a-2)x+7=5x+b has infinitely many solutions. Find a+b.","[\"\",[]]","14"],
  "PV2-DR-ALG-linear_equations-2-10": ["parameter_from_known_solution","12k−6=42, k=4","The equation 2(kx-3)=5x+12 has solution x=6. Find k.","[\"\",[]]","4"],
  "PV2-DR-ALG-linear_equations_two_variables-1-01": ["x_intercept_zero_y","At an x-intercept y=0","To find the x-intercept of 3x+2y=18, which substitution should you make?","[\"\",[\"x=0\",\"y=0\",\"x=y\",\"y=1\"]]","y=0"],
  "PV2-DR-ALG-linear_equations_two_variables-1-02": ["check_point_on_line","2×1+1=3, so (1,3) fits","Which point lies on y=2x+1?","[\"\",[\"(1,2)\",\"(1,3)\",\"(2,4)\",\"(3,8)\"]]","(1,3)"],
  "PV2-DR-ALG-linear_equations_two_variables-1-03": ["calculate_x_intercept","3x=18 at y=0; x=6","Find the x-intercept of 3x+2y=18.","[\"\",[]]","6"],
  "PV2-DR-ALG-linear_equations_two_variables-1-04": ["calculate_y_intercept","5y=20 at x=0; y=4","Find the y-intercept of 4x+5y=20.","[\"\",[]]","4"],
  "PV2-DR-ALG-linear_equations_two_variables-1-05": ["slope_from_two_points","(13−5)/(6−2)=2","Find the slope through (2,5) and (6,13).","[\"\",[]]","2"],
  "PV2-DR-ALG-linear_equations_two_variables-1-06": ["intercept_from_point_slope","5=3×2+b, b=−1","A line has slope 3 and passes through (2,5). What is its y-intercept?","[\"\",[]]","-1"],
  "PV2-DR-ALG-linear_equations_two_variables-1-07": ["parallel_line_intercept","Same slope −2; 4=−2+b, b=6","A line is parallel to y=-2x+5 and passes through (1,4). What is its y-intercept?","[\"\",[]]","6"],
  "PV2-DR-ALG-linear_equations_two_variables-1-08": ["interpret_slope_rate","2.5 is incremental cost per mile","A line C(m)=4+2.5m models taxi cost. What does 2.5 represent?","[\"\",[\"starting fee\",\"cost per mile\",\"total miles\",\"total cost\"]]","cost per mile"],
  "PV2-DR-ALG-linear_equations_two_variables-1-09": ["perpendicular_negative_reciprocal","m₁m₂=−1, so m₂=−3/2","What is the slope of a line perpendicular to a line with slope 2/3?","[\"\",[]]","-3/2"],
  "PV2-DR-ALG-linear_equations_two_variables-1-10": ["standard_form_from_intercepts","x/4+y/6=1 gives 3x+2y=12; sum 5","A line has x-intercept 4 and y-intercept 6. Written as Ax+By=12 with positive integer A,B, find A+B.","[\"\",[]]","5"],
  "PV2-DR-ALG-linear_equations_two_variables-2-01": ["select_slope_intercept_form","Isolate y to read slope directly","For 2x-4y=8, what is fastest if the question asks only for slope?","[\"\",[\"make a table\",\"solve for y\",\"find both intercepts\",\"use distance formula\"]]","solve for y"],
  "PV2-DR-ALG-linear_equations_two_variables-2-02": ["slope_from_standard_form","y=x/2−2, slope 1/2","What is the slope of 2x-4y=8?","[\"\",[]]","1/2"],
  "PV2-DR-ALG-linear_equations_two_variables-2-03": ["intercept_from_two_points","Slope −12/4=−3; 4=3+b, b=1","Find the y-intercept of the line through (-1,4) and (3,-8).","[\"\",[]]","1"],
  "PV2-DR-ALG-linear_equations_two_variables-2-04": ["parameter_parallel_slopes","−k/6=−2/3, k=4","The line kx+6y=12 is parallel to 2x+3y=7. Find k.","[\"\",[]]","4"],
  "PV2-DR-ALG-linear_equations_two_variables-2-05": ["parameter_perpendicular_slopes","a−1=−3, a=−2","The line y=(a-1)x+2 is perpendicular to a line with slope 1/3. Find a.","[\"\",[]]","-2"],
  "PV2-DR-ALG-linear_equations_two_variables-2-06": ["classify_parallel_distinct","y=2x−3 and y=2x−5 have equal slope, different intercepts","What is the relationship between 4x-2y=6 and 2x-y=5?","[\"\",[\"same line\",\"parallel distinct lines\",\"perpendicular\",\"intersect at origin\"]]","parallel distinct lines"],
  "PV2-DR-ALG-linear_equations_two_variables-2-07": ["point_slope_form","y−(−2)=4(x−3)","Which equation represents a line through (3,-2) with slope 4?","[\"\",[\"y+2=4(x-3)\",\"y-2=4(x+3)\",\"y+3=4(x-2)\",\"y=3x+4\"]]","y+2=4(x-3)"],
  "PV2-DR-ALG-linear_equations_two_variables-2-08": ["slope_from_two_points","(38−14)/(8−2)=4","A quantity is 14 when x=2 and 38 when x=8, and changes linearly. Find the rate of change.","[\"\",[]]","4"],
  "PV2-DR-ALG-linear_equations_two_variables-2-09": ["slope_from_intercepts","(0−4)/(8−0)=−1/2","A line has x-intercept 8 and y-intercept 4. Find its slope.","[\"\",[]]","-1/2"],
  "PV2-DR-ALG-linear_equations_two_variables-2-10": ["perpendicular_line_intercept","New slope −1/2; point (4,0); b=2","A line is perpendicular to 2x-y=7 and passes through the x-intercept of 3x+y=12. Find the y-intercept of the new line.","[\"\",[]]","2"],
  "PV2-DR-ALG-linear_functions-1-01": ["read_initial_value","At x=0, y=7","In y=3x+7, which number is the starting value?","[\"\",[\"3\",\"7\",\"10\",\"x\"]]","7"],
  "PV2-DR-ALG-linear_functions-1-02": ["recognize_constant_additive_change","Equal time steps add the same 5","Which description is linear?","[\"\",[\"doubles every hour\",\"increases by 5 every hour\",\"increases by 5% every hour\",\"squares every input\"]]","increases by 5 every hour"],
  "PV2-DR-ALG-linear_functions-1-03": ["read_slope_coefficient","Coefficient of x is −4","What is the slope of y=-4x+11?","[\"\",[]]","-4"],
  "PV2-DR-ALG-linear_functions-1-04": ["evaluate_linear_function","4×6−7=17","If f(x)=4x-7, find f(6).","[\"\",[]]","17"],
  "PV2-DR-ALG-linear_functions-1-05": ["slope_from_table","(11−5)/2=3","A table contains (0,5),(2,11),(4,17). Find the slope.","[\"\",[]]","3"],
  "PV2-DR-ALG-linear_functions-1-06": ["intercept_from_two_points","m=2; 5=2×2+b, b=1","Find the equation y=mx+b through (2,5) and (6,13). Enter b.","[\"\",[]]","1"],
  "PV2-DR-ALG-linear_functions-1-07": ["interpret_slope_rate","8 liters added for each minute","A(t)=120+8t models water in a tank. What does 8 mean?","[\"\",[\"initial liters\",\"liters added per minute\",\"final liters\",\"minutes\"]]","liters added per minute"],
  "PV2-DR-ALG-linear_functions-1-08": ["equalize_linear_models","18+6x=9x, x=6","Plan A costs 18+6x; Plan B costs 9x. At what x do they cost the same?","[\"\",[]]","6"],
  "PV2-DR-ALG-linear_functions-1-09": ["consistent_slope_point_order","Both coordinate differences must use the same subtraction order","When using m=(y2-y1)/(x2-x1), what must stay consistent?","[\"\",[\"only numerator order\",\"only denominator order\",\"the same point order in numerator and denominator\",\"signs do not matter\"]]","the same point order in numerator and denominator"],
  "PV2-DR-ALG-linear_functions-1-10": ["intercept_from_two_points","m=9/3=3; 7=6+b, b=1","A linear function has f(2)=7 and f(5)=16. Find f(0).","[\"\",[]]","1"],
  "PV2-DR-ALG-linear_functions-2-01": ["recognize_constant_additive_change","Equal x steps and y differences imply constant slope","A table has equal x-steps and equal y-differences. Which family should you test first?","[\"\",[\"linear\",\"exponential\",\"quadratic\",\"radical\"]]","linear"],
  "PV2-DR-ALG-linear_functions-2-02": ["recognize_constant_multiplicative_change","Successive terms are multiplied by 2","Values 5,10,20,40 occur for x=0,1,2,3. Which pattern is present?","[\"\",[\"constant difference\",\"constant ratio\",\"no pattern\",\"constant slope 5\"]]","constant ratio"],
  "PV2-DR-ALG-linear_functions-2-03": ["slope_from_two_points","18/6=3","A line passes through (3,14) and (9,32). Find its slope.","[\"\",[]]","3"],
  "PV2-DR-ALG-linear_functions-2-04": ["solve_linear_function_input","2.5x=20, x=8","If f(x)=2.5x+4, for what x is f(x)=24?","[\"\",[]]","8"],
  "PV2-DR-ALG-linear_functions-2-05": ["intercept_from_two_points","m=−12/6=−2; 9=4+b, b=5","A linear function has f(-2)=9 and f(4)=-3. Find f(0).","[\"\",[]]","5"],
  "PV2-DR-ALG-linear_functions-2-06": ["slope_from_changes","18/6=3","y increases by 18 when x increases by 6. What is the slope?","[\"\",[]]","3"],
  "PV2-DR-ALG-linear_functions-2-07": ["distinguish_exponential_from_linear","x occurs in exponent of 1.2","Which equation is **not** linear?","[\"\",[\"y=3x-1\",\"2x+y=8\",\"y=4(1.2)^x\",\"y=7\"]]","y=4(1.2)^x"],
  "PV2-DR-ALG-linear_functions-2-08": ["equalize_linear_models","3x=18, x=6","Find the x-coordinate where 5x+2=2x+20 as an intersection of two linear functions.","[\"\",[]]","6"],
  "PV2-DR-ALG-linear_functions-2-09": ["interpret_slope_from_context","(31−7)/8=3 dollars per mile","A taxi costs $7 at 0 miles and $31 at 8 miles. Find the cost per mile.","[\"\",[]]","3"],
  "PV2-DR-ALG-linear_functions-2-10": ["solve_input_from_two_points","m=4,b=3; 4x+3=51 gives 12","A linear function satisfies f(2)=11 and f(8)=35. Find the value of x for which f(x)=51.","[\"\",[]]","12"],
  "PV2-DR-ALG-linear_inequalities-1-01": ["translate_at_least","At least includes 18 and greater values","“At least 18” translates to:","[\"\",[\"x>18\",\"x≥18\",\"x<18\",\"x≤18\"]]","x≥18"],
  "PV2-DR-ALG-linear_inequalities-1-02": ["translate_at_most","No more than includes 50 and smaller values","“No more than 50” translates to:","[\"\",[\"x≥50\",\"x>50\",\"x≤50\",\"x<50\"]]","x≤50"],
  "PV2-DR-ALG-linear_inequalities-1-03": ["positive_coefficient_boundary","3x<15 gives x<5","Solve 3x+5<20. Enter the boundary value.","[\"\",[]]","5"],
  "PV2-DR-ALG-linear_inequalities-1-04": ["negative_coefficient_boundary","Divide by −2 and reverse: x<−4","Solve -2x>8. Enter the boundary value.","[\"\",[]]","-4"],
  "PV2-DR-ALG-linear_inequalities-1-05": ["interpret_compound_interval","2 excluded, 7 included","Which describes 2<x≤7?","[\"\",[\"x is outside 2 and 7\",\"x is greater than 2 and at most 7\",\"x≥7\",\"x≤2\"]]","x is greater than 2 and at most 7"],
  "PV2-DR-ALG-linear_inequalities-1-06": ["check_point_strict_inequality","For (2,4), 4>3 is true","Which point satisfies y>2x-1?","[\"\",[\"(2,2)\",\"(2,3)\",\"(2,4)\",\"(3,4)\"]]","(2,4)"],
  "PV2-DR-ALG-linear_inequalities-1-07": ["negative_coefficient_boundary","−3x≤12 gives x≥−4","Solve 5-3x≤17. Enter the boundary value.","[\"\",[]]","-4"],
  "PV2-DR-ALG-linear_inequalities-1-08": ["maximize_integer_budget","48+9n≤120, n≤8","A student has $120. A calculator costs $48, notebooks $9 each. What is the greatest number of notebooks that can be bought?","[\"\",[]]","8"],
  "PV2-DR-ALG-linear_inequalities-1-09": ["explain_negative_sign_reversal","Dividing by a negative reverses order","Why does the sign reverse in -4x≥20?","[\"\",[\"because 20 is positive\",\"because we divide by a negative number\",\"because x is unknown\",\"it should not reverse\"]]","because we divide by a negative number"],
  "PV2-DR-ALG-linear_inequalities-1-10": ["maximize_integer_budget","15+7v≤64, v≤7","A club charges $15 plus $7 per visit. A member can spend at most $64. What is the greatest number of visits?","[\"\",[]]","7"],
  "PV2-DR-ALG-linear_inequalities-2-01": ["identify_negative_division_step","After subtracting 3, divide by −6 and reverse","In -6x+3≤15, what operation creates the critical sign decision?","[\"\",[\"adding 3\",\"subtracting 3\",\"dividing by -6\",\"multiplying by 0\"]]","dividing by -6"],
  "PV2-DR-ALG-linear_inequalities-2-02": ["strict_inequality_graph_boundary","Strict < excludes equality; dashed boundary","For y<3x+2, should the boundary line be solid or dashed?","[\"\",[\"solid\",\"dashed\",\"invisible\",\"vertical\"]]","dashed"],
  "PV2-DR-ALG-linear_inequalities-2-03": ["negative_coefficient_boundary","−6x+3≤15 gives x≥−2","Solve -3(2x-1)≤15. Enter the boundary value.","[\"\",[]]","-2"],
  "PV2-DR-ALG-linear_inequalities-2-04": ["solve_compound_inequality","Subtract 1 then divide by 2: 2≤x<6","Which interval solves 5≤2x+1<13?","[\"\",[\"2≤x<6\",\"2<x≤6\",\"x<2 or x≥6\",\"x≤2\"]]","2≤x<6"],
  "PV2-DR-ALG-linear_inequalities-2-05": ["minimize_integer_threshold","120+35w≥500; w≥380/35, ceiling 11","A student has $120 saved and adds $35 per week. What is the least whole number of weeks needed to reach at least $500?","[\"\",[]]","11"],
  "PV2-DR-ALG-linear_inequalities-2-06": ["check_point_strict_inequality","5=2×2+1, strict > excludes boundary","Does the point (2,5) satisfy y>2x+1?","[\"\",[\"yes\",\"no, it is exactly on the boundary\",\"no, because x is positive\",\"impossible to tell\"]]","no, it is exactly on the boundary"],
  "PV2-DR-ALG-linear_inequalities-2-07": ["check_intersection_of_inequalities","3≥3 and 3<4 both hold","Which point satisfies both y≥x and y<4?","[\"\",[\"(3,3)\",\"(4,4)\",\"(5,2)\",\"(1,5)\"]]","(3,3)"],
  "PV2-DR-ALG-linear_inequalities-2-08": ["parameter_from_inequality_boundary","6/a=2 with a positive, a=3","For positive a, the inequality ax+4>10 has solution x>2. Find a.","[\"\",[]]","3"],
  "PV2-DR-ALG-linear_inequalities-2-09": ["negative_coefficient_boundary","−5x>15 gives x<−3","Solve 2-5x>17. Enter the boundary value.","[\"\",[]]","-3"],
  "PV2-DR-ALG-linear_inequalities-2-10": ["constrained_integer_revenue","480+12a≥960 and a≤40 imply a=40","Student tickets cost $8, adult tickets $12. At least $960 revenue is required. If exactly 60 student tickets are sold and at most 100 total tickets may be sold, what is the minimum number of adult tickets?","[\"\",[]]","40"],
  "PV2-DR-ALG-systems_of_equations-1-01": ["select_substitution","y already isolated, substitute into other equation","If one equation is already y=2x+1, which method is usually most natural?","[\"\",[\"substitution\",\"elimination\",\"quadratic formula\",\"unit conversion\"]]","substitution"],
  "PV2-DR-ALG-systems_of_equations-1-02": ["select_elimination","Opposite y coefficients cancel when added","If one equation has +y and the other -y, which method is immediately attractive?","[\"\",[\"substitution\",\"elimination\",\"factoring\",\"percentage change\"]]","elimination"],
  "PV2-DR-ALG-systems_of_equations-1-03": ["solve_elimination_add","Add equations: 2x=10, x=5","For x+y=9 and x-y=1, find x.","[\"\",[]]","5"],
  "PV2-DR-ALG-systems_of_equations-1-04": ["solve_substitution","x=5−y; 10−2y+3y=13 gives y=3","For 2x+3y=13 and x+y=5, find y.","[\"\",[]]","3"],
  "PV2-DR-ALG-systems_of_equations-1-05": ["classify_parallel_no_solution","Equal slopes and different intercepts give no intersection","How many solutions do y=2x+1 and y=2x-4 have?","[\"\",[\"0\",\"1\",\"2\",\"infinitely many\"]]","0"],
  "PV2-DR-ALG-systems_of_equations-1-06": ["classify_equivalent_infinite","Divide second equation by 2, obtaining first","How many solutions do y=3x-1 and 2y=6x-2 have?","[\"\",[\"0\",\"1\",\"2\",\"infinitely many\"]]","infinitely many"],
  "PV2-DR-ALG-systems_of_equations-1-07": ["solve_substitution","2x+(x+2)=11, x=3","Solve y=x+2 and 2x+y=11. Find x.","[\"\",[]]","3"],
  "PV2-DR-ALG-systems_of_equations-1-08": ["model_two_quantity_revenue","6s+10(120−s)=920; s=70","A school sold 120 tickets. Student tickets cost $6, adult tickets $10, and revenue was $920. How many student tickets were sold?","[\"\",[]]","70"],
  "PV2-DR-ALG-systems_of_equations-1-09": ["classify_parallel_no_solution","Equal slopes and distinct intercepts never intersect","Two lines have the same slope but different y-intercepts. The system has:","[\"\",[\"one solution\",\"no solution\",\"infinitely many solutions\",\"always (0,0)\"]]","no solution"],
  "PV2-DR-ALG-systems_of_equations-1-10": ["parameter_parallel_no_solution","k=3 matches slope with different intercepts","For what k do y=kx+2 and y=3x-4 have no solution?","[\"\",[]]","3"],
  "PV2-DR-ALG-systems_of_equations-2-01": ["select_elimination","Adding equations cancels +2y and −2y","For 3x+2y=14 and 5x-2y=10, which first move is shortest?","[\"\",[\"add equations\",\"solve both for y\",\"graph by hand\",\"divide everything by x\"]]","add equations"],
  "PV2-DR-ALG-systems_of_equations-2-02": ["select_substitution","y already isolated; substitute 4x−3","For y=4x-3 and 2x+y=15, which method is shortest?","[\"\",[\"substitution\",\"elimination after multiplying both by 100\",\"distance formula\",\"factoring\"]]","substitution"],
  "PV2-DR-ALG-systems_of_equations-2-03": ["solve_elimination_add","8x=24, x=3","Solve 3x+2y=14, 5x-2y=10. Find x.","[\"\",[]]","3"],
  "PV2-DR-ALG-systems_of_equations-2-04": ["parameter_equivalent_system","Equal y coefficients and constants require k=3","For what k do kx+2y=6 and 3x+2y=6 have infinitely many solutions?","[\"\",[]]","3"],
  "PV2-DR-ALG-systems_of_equations-2-05": ["parameter_parallel_no_solution","Double second equation: 2x+4y=14 vs 8; k=4","For what k do 2x+ky=8 and x+2y=7 have no solution?","[\"\",[]]","4"],
  "PV2-DR-ALG-systems_of_equations-2-06": ["verify_both_system_equations","A solution pair must satisfy both equations","A student solves only the first equation of a system and stops. What has not been checked?","[\"\",[\"whether the pair satisfies both equations\",\"whether x is positive\",\"whether slope exists\",\"whether units are metric\"]]","whether the pair satisfies both equations"],
  "PV2-DR-ALG-systems_of_equations-2-07": ["classify_equivalent_infinite","0=0 after elimination is consistent with equivalent linear equations","A system reduces to 0=0. This means:","[\"\",[\"no solution\",\"exactly one solution\",\"infinitely many solutions if equations are equivalent\",\"x=0 only\"]]","infinitely many solutions if equations are equivalent"],
  "PV2-DR-ALG-systems_of_equations-2-08": ["model_two_quantity_revenue","12a+8(30−a)=300; a=15","Adult tickets cost $12, student tickets $8. A group buys 30 tickets for $300. How many adult tickets were bought?","[\"\",[]]","15"],
  "PV2-DR-ALG-systems_of_equations-2-09": ["equalize_linear_models","25+4m=10+7m, m=5","Plan A costs 25+4m; Plan B costs 10+7m. At what m are costs equal?","[\"\",[]]","5"],
  "PV2-DR-ALG-systems_of_equations-2-10": ["parameter_from_known_solution","3×2−y=4 gives y=2; 2k+4=10 gives k=3","The system kx+2y=10 and 3x-y=4 has a solution with x=2. Find k.","[\"\",[]]","3"],
  "CS-001": ["bytes_to_bits","3×8=24","How many bits are in 3 bytes?","[]","24"],
  "CS-002": ["kibibytes_to_bytes","2×1024=2048","A file occupies 2 KiB. How many bytes is that?","[]","2048"],
  "CS-003": ["binary_to_decimal_place_value","8+2+1=11","Convert binary 1011₂ to decimal.","[]","11"],
  "CS-004": ["decimal_to_binary_place_value","18=16+2, hence 10010₂","Write decimal 18 in binary (digits only).","[]","10010"],
  "CS-005": ["trace_sequential_reassignment","x changes 4→7→14","What is x after the Python code executes?\nx = 4\nx = x + 3\nx = x * 2","[]","14"],
  "CS-006": ["integer_remainder","17=3×5+2","What is 17 % 5 in Python?","[]","2"],
  "CS-007": ["trace_range_sum","1+2+3+4=10","What does Python print?\ns = 0\nfor i in range(1, 5):\n    s += i\nprint(s)","[]","10"],
  "CS-008": ["range_step_iteration_count","range gives 2,5,8","How many times does the body of for i in range(2, 10, 3) execute?","[]","3"],
  "CS-009": ["zero_based_list_index","Index 2 is the third element, 9","Given a = [4, 7, 9, 12], what is a[2]?","[]","9"],
  "CS-010": ["evaluate_function_return","2×4+1=9","What does f(4) return?\ndef f(x):\n    return 2*x + 1","[]","9"],
  "CS-011": ["spreadsheet_arithmetic_mean","(4+6+8)/3=6","Cells A1:A3 contain 4, 6, 8. What is =AVERAGE(A1:A3)?","[]","6"],
  "CS-012": ["linear_search_worst_case_comparisons","All 80 elements are compared","In the worst case, linear search checks all 80 list elements. How many comparisons with the target does it perform?","[]","80"],
  "CS-013": ["identify_volatile_working_memory","RAM temporarily holds working data, unlike SSD","Which component temporarily stores data while programs run?","[\"SSD\",\"RAM\",\"Monitor\",\"Keyboard\"]","RAM"],
  "CS-014": ["identify_csv_tabular_format","CSV represents rows and fields as delimited text","Which file type commonly contains tabular data as plain text?","[\"PNG\",\"MP3\",\"CSV\",\"EXE\"]","CSV"],
  "CS-015": ["boolean_and_evaluation","True AND False is False","What is True and False in Python?","[\"True\",\"False\",\"None\",\"Error\"]","False"],
  "CS-016": ["trace_if_elif_else_selection","7>10 false; 7>5 true; B only","What does this Python code print?\nx = 7\nif x > 10:\n    print('A')\nelif x > 5:\n    print('B')\nelse:\n    print('C')","[\"A\",\"C\",\"A and B\",\"B\"]","B"],
  "CS-017": ["dns_name_resolution","DNS resolves domain names to address records","What is a primary purpose of DNS?","[\"Resolve domain names to IP addresses\",\"Encrypt every network packet\",\"Store all web pages\",\"Measure CPU speed\"]","Resolve domain names to IP addresses"],
  "CS-018": ["phishing_independent_verification","Avoid the untrusted link; independently verify via official site","An unexpected email asks you to sign in through a link. What is the safer action?","[\"Enter your password via the link\",\"Forward it to every friend\",\"Open the official site independently and verify the request\",\"Send your password to the sender\"]","Open the official site independently and verify the request"],
  "CS-019": ["primary_key_uniqueness_nonnull","Primary key uniquely identifies rows; its columns are nonnull","What property must a relational table's primary key have?","[\"All values are identical\",\"Uniquely identifies a row and cannot contain NULL\",\"Always consists of text\",\"Always has exactly one column\"]","Uniquely identifies a row and cannot contain NULL"],
  "CS-020": ["sql_where_inclusive_threshold",">=80 includes 80 and greater values","Which SQL query selects only rows with score at least 80?","[\"SELECT * FROM students WHERE score >= 80\",\"SELECT * FROM students WHERE score < 80\",\"SELECT * FROM students ORDER BY score\",\"SELECT * FROM students WHERE score = 80\"]","SELECT * FROM students WHERE score >= 80"],
  "CS-021": ["binary_search_sorted_precondition","Sorted order enables half-interval elimination","What condition is required for ordinary binary search in an array?","[\"All elements must be negative\",\"The size must be exactly 100\",\"Elements must be sorted by the search key\",\"The array must contain no numbers\"]","Elements must be sorted by the search key"],
  "CS-022": ["list_index_out_of_bounds","Length three permits indices 0–2 only","Python raises IndexError when a[3] is accessed for a=[10,20,30]. Why?","[\"Numbers cannot be stored in a list\",\"Index 3 is outside the list\",\"The list needs sorting\",\"Python does not support lists\"]","Index 3 is outside the list"],
  "CS-023": ["recognize_private_personal_data","Private phone numbers and addresses identify students","Which data should not be published in an open school project without permission?","[\"A fictional list of colors\",\"Public mathematical formulas\",\"Randomly generated numbers\",\"Students' private phone numbers and addresses\"]","Students' private phone numbers and addresses"],
  "CS-024": ["ai_claim_primary_source_verification","Confidence is not evidence; verify against reliable primary evidence","An AI system produces a convincing but unverified fact. How should you use it in a report?","[\"Treat it as true because the answer sounds confident\",\"Verify against a reliable primary source and cite it\",\"Remove all references\",\"Invent a research author\"]","Verify against a reliable primary source and cite it"],
  "CS-025": ["binary_addition_carry","5+3=8=1000₂","Add 101₂ and 11₂. Write the binary result without a subscript.","[]","1000"],
  "CS-026": ["uncompressed_bitmap_storage","20×10×8/8=200 bytes","An uncompressed image has 20×10 pixels at 8 bits per pixel. How many bytes does the pixel array alone occupy?","[]","200"],
  "CS-027": ["spreadsheet_relative_row_copy","Copy down shifts A2 to A3","B2 contains =A2*2. Copy it one row down to B3. What row number will the reference to column A contain?","[]","3"],
  "CS-028": ["boolean_or_truth_count","01,10,11 satisfy OR","For how many of the four Boolean input pairs A,B is A or B true?","[]","3"],
  "CS-029": ["integer_floor_division","23=5×4+3, quotient 5","What does 23 // 4 return in Python?","[]","5"],
  "CS-030": ["zero_based_last_index","Eight columns are numbered 0–7","An image is 8 pixels wide. With zero-based column indices, what is the final column index?","[]","7"],
  "CS-031": ["nested_loop_iteration_product","3×4=12 iterations","How many times is print executed?\nfor i in range(3):\n    for j in range(4):\n        print(i, j)","[]","12"],
  "CS-032": ["filtered_sum_accumulator","Even values 2+8=10","What does Python print?\ns = 0\nfor n in [2, 5, 8, 11]:\n    if n % 2 == 0:\n        s += n\nprint(s)","[]","10"],
  "CS-033": ["sql_count_filtered_rows","80,90,100 satisfy the predicate","A students table has scores 50, 80, 90, 100. What does SELECT COUNT(*) FROM students WHERE score >= 80 return?","[]","3"],
  "CS-034": ["binary_search_trace","Check 8 then 12","Search for 12 in sorted [2,4,6,8,10,12,14]. Binary search checks the middle element and then the middle of the remaining interval. How many elements are checked before and including finding 12?","[]","2"],
  "CS-035": ["list_element_mutation","a[1] becomes 2+6=8","What does Python print?\na = [2, 4, 6]\na[1] = a[0] + a[2]\nprint(a[1])","[]","8"],
  "CS-036": ["transfer_duration_bits_per_second","12 MB=96 Mbit; 96/24=4 s","A 12 MB file (1 MB=1,000,000 bytes) is sent over a 24 Mbit/s link. Ignoring overhead, how many seconds does transmission take?","[]","4"],
  "CS-037": ["hexadecimal_to_decimal_place_value","2×16+10=42","Convert hexadecimal 2A₁₆ to decimal.","[]","42"],
  "CS-038": ["utf8_ascii_storage_bits","Three one-byte letters ×8=24 bits","In UTF-8 each Latin letter in CAT occupies one byte. How many bits does the word occupy without extra data?","[]","24"],
  "CS-039": ["spreadsheet_absolute_reference","$A$1 fixes both coordinates","B2 contains =$A$1+C2. Copy it to B5. What row number will the reference to column A contain?","[]","1"],
  "CS-040": ["python_slice_exclusive_stop","Indices 1,2,3 spell LMA","What does Python print?\ns = 'ALMATY'\nprint(s[1:4])","[]","LMA"],
  "CS-041": ["sql_count_nonnull_values","COUNT(score) counts 5 and 8 only","A table has four rows: score = 5, NULL, 8, NULL. What does SELECT COUNT(score) FROM results return?","[]","2"],
  "CS-042": ["bubble_sort_single_pass","4 moves past 1,3,2 to the final position","One left-to-right bubble-sort pass runs on [4,1,3,2], swapping adjacent elements when the left is larger. Which number ends up last?","[]","4"],
  "CS-043": ["color_depth_state_count","2⁴=16 patterns","A pixel uses 4 bits. How many distinct colors can be encoded?","[]","16"],
  "CS-044": ["spreadsheet_sum_range","7+2+8=17","A1:A4 contain 3, 7, 2, 8. What does =SUM(A2:A4) return?","[]","17"],
  "CS-045": ["boolean_nand_truth_count","NOT AND is false only for 11","For how many of the four Boolean input pairs A,B is not (A and B) true?","[]","3"],
  "CS-046": ["while_loop_exit_trace","1→2→4→8→16, then exits","What does Python print?\nx = 1\nwhile x < 10:\n    x *= 2\nprint(x)","[]","16"],
  "CS-047": ["sql_group_by_distinct_groups","Distinct cities A and B form two groups","Table orders contains city values A, A, B, A, B. How many rows does SELECT city, COUNT(*) FROM orders GROUP BY city return?","[]","2"],
  "CS-048": ["python_local_global_scope","Local f returns 5; global x is 10; total 15","What does Python print?\nx = 10\ndef f():\n    x = 3\n    return x + 2\nprint(x + f())","[]","15"],
  "CS-049": ["compression_percentage_reduction","(800−200)/800×100=75","An original file is 800 bytes and its compressed version is 200 bytes. By what percentage did its size decrease? Enter a number without %.","[]","75"],
  "CS-050": ["spreadsheet_if_condition","49>=50 is false; IF returns 0","A1 contains 49. What does =IF(A1>=50,1,0) return?","[]","0"],
  "CS-051": ["dictionary_frequency_count","ABBA contains B twice","What does Python print?\nd = {}\nfor c in 'ABBA':\n    d[c] = d.get(c, 0) + 1\nprint(d['B'])","[]","2"],
  "CS-052": ["sql_inner_join_match_multiplicity","Customer 1 matches twice, customer 2 once","Table customers has ids 1 and 2. Table orders has customer_id values 1,1,2,3. How many rows does an INNER JOIN on customers.id=orders.customer_id return?","[]","3"],
  "CS-053": ["binary_addition_carry","7+1=8=1000₂","Add 111₂ and 001₂. Write the binary result without a subscript.","[]","1000"],
  "CS-054": ["euclidean_gcd_trace","(48,18)→(18,12)→(12,6)→(6,0)","What does Python print?\na, b = 48, 18\nwhile b != 0:\n    a, b = b, a % b\nprint(a)","[]","6"],
  "CS-055": ["spreadsheet_count_numeric_cells","7,0,12 count; blank and text do not","A1:A5 contain 7, text 'absent', 0, a blank cell and 12. What does =COUNT(A1:A5) return?","[]","3"],
  "CS-056": ["prefix_sum_range_difference","Prefix [0,3,4,8,10]; 8−3=5","What does Python print?\na = [3, 1, 4, 2]\np = [0]\nfor v in a:\n    p.append(p[-1] + v)\nprint(p[3] - p[1])","[]","5"],
  "CS-057": ["spreadsheet_average_blank_vs_zero","(8+0+10)/3=6; blank excluded","A1:A4 contain 8, a blank cell, 0, and 10. What does =AVERAGE(A1:A4) return?","[]","6"],
  "CS-058": ["stack_lifo_trace","Push 4,7; pop 7; push 2; pop 2","What does Python print?\ns = []\ns.append(4)\ns.append(7)\ns.pop()\ns.append(2)\nprint(s.pop())","[]","2"],
  "CS-059": ["spreadsheet_max_minus_min","12−(−3)=15","Cells B1:B4 contain 12, −3, 0 and 8. Find =MAX(B1:B4)-MIN(B1:B4).","[]","15"],
  "CS-060": ["queue_fifo_trace","Remove 4 first; next removal is 7","What does Python print?\nfrom collections import deque\nq = deque([4,7])\nq.append(2)\nq.popleft()\nq.append(9)\nprint(q.popleft())","[]","7"],
  "CS-061": ["bits_to_bytes","96/8=12","A file contains 96 bits. How many bytes is that?","[]","12"],
  "CS-062": ["binary_to_decimal_place_value","16+4+1=21","What is the decimal value of binary 10101₂?","[]","21"],
  "CS-063": ["decimal_megabytes_to_kilobytes","3×1000=3000 KB as specified","A drive holds 3 MB. Given 1 MB = 1000 KB, how many KB fit?","[]","3000"],
  "CS-064": ["uncompressed_bitmap_storage","16×9×1/8=18 bytes","A 16×9 monochrome image uses 1 bit per pixel, without headers or row padding. How many bytes are needed?","[]","18"],
  "CS-065": ["python_arithmetic_precedence","18−12+2=8","What does print(18 - 3 * 4 + 2) print?","[]","8"],
  "CS-066": ["python_assignment_value_snapshot","b receives 3+4 before a changes","What is b after this code?\na=3\nb=a+4\na=10","[]","7"],
  "CS-067": ["trace_constant_loop_increment","2+4×3=14","What does this code print?\nx=2\nfor i in range(4):\n    x=x+3\nprint(x)","[]","14"],
  "CS-068": ["python_string_length_including_spaces","A, space, B, space, C: five characters","What does print(len('A B C')) print?","[]","5"],
  "CS-069": ["spreadsheet_product_cells","7×120=840","B2 contains 7 and C2 contains 120. Find =B2*C2 (cost in tenge).","[]","840"],
  "CS-070": ["spreadsheet_countif_threshold","9,9,12 qualify","A1:A5 contain 4,9,9,12,3. What is =COUNTIF(A1:A5,\">=9\")?","[]","3"],
  "CS-071": ["spreadsheet_sumif_threshold","8+10=18","A1:A4 contain 2,8,5,10. Find =SUMIF(A1:A4,\">5\").","[]","18"],
  "CS-072": ["spreadsheet_relative_column_copy","A2+B2 shifts to B2+C2=5+7","C2 contains =A2+B2. Copy the formula to D2. A2=2, B2=5, C2=7. What number does D2 show?","[]","12"],
  "CS-073": ["boolean_or_truth_count","01,10,11 satisfy OR","For Boolean variables A,B, how many of the four combinations make A or B true?","[]","3"],
  "CS-074": ["boolean_xor_truth_count","Only 01 and 10 have exactly one on switch","A lamp lights when exactly one of two switches is on. How many of the four states light it?","[]","2"],
  "CS-075": ["integer_quotient_complete_groups","41=6×6+5, six full groups","A box fits 6 parts. There are 41 parts. How many boxes can be filled completely?","[]","6"],
  "CS-076": ["inclusive_exclusive_integer_interval","3,4,5,6,7 satisfy interval","How many integers satisfy 3 <= x < 8?","[]","5"],
  "CS-077": ["mfa_additional_authentication_factor","MFA requires a factor beyond compromised password","What better protects a school account if its password becomes known to someone else?","[\"Reuse the same password\",\"Enable multi-factor authentication\",\"Post the password in a public chat\",\"Disable login alerts\"]","Enable multi-factor authentication"],
  "CS-078": ["backup_independent_recovery_copy","A tested separate copy survives drive failure","A report is stored on only one laptop. What helps recover it if the drive fails?","[\"Rename the document\",\"Change the wallpaper\",\"Create a tested separate backup\",\"Create a shortcut on the same drive\"]","Create a tested separate backup"],
  "CS-079": ["ai_prompt_data_minimization","Send task only, not personal or authentication data","A student wants AI to explain a problem. What is better to send?","[\"Only the problem without personal data\",\"Account password\",\"Photo of an identity document\",\"Classmates' phone numbers\"]","Only the problem without personal data"],
  "CS-080": ["ai_hint_independent_transfer","Request hint, solve, then test independent transfer","How should you use AI to learn to solve equations independently?","[\"Copy answers without reading\",\"Ask AI to do all homework\",\"Ask only for the final number\",\"Request a hint, solve, then verify a new problem\"]","Request a hint, solve, then verify a new problem"],
  "CS-081": ["hexadecimal_fixed_width_state_count","16²=256 combinations","How many distinct values can be written with exactly two hexadecimal digits, including 00?","[]","256"],
  "CS-082": ["pcm_audio_sample_storage","8000×16×3/8=48000 bytes","Uncompressed mono audio: 8000 samples/s, 16 bits/sample, 3 seconds. How many bytes are used by samples alone?","[]","48000"],
  "CS-083": ["python_slice_step_sum","Indices 1,3,5 give 5+11+17=33","What does print(sum([2,5,8,11,14,17][1:6:2])) print?","[]","33"],
  "CS-084": ["python_list_alias_mutation","b aliases a; append changes shared list length to 3","What does this code print?\na=[2,4]\nb=a\nb.append(9)\nprint(len(a))","[]","3"],
  "CS-085": ["python_break_terminates_loop","3+5=8; zero stops before 9","What does this code print?\ns=0\nfor x in [3,5,0,9]:\n    if x==0: break\n    s+=x\nprint(s)","[]","8"],
  "CS-086": ["python_continue_skips_iteration","Skip even 2 and 4; sum 3+5=8","What does this code print?\ns=0\nfor x in [2,3,4,5]:\n    if x%2==0: continue\n    s+=x\nprint(s)","[]","8"],
  "CS-087": ["function_composition_evaluation","f(4)=7, g(7)=14","What does this code print?\ndef f(x): return x+3\ndef g(x): return 2*x\nprint(g(f(4)))","[]","14"],
  "CS-088": ["array_insertion_shift_count","All four existing elements shift right","Insert 3 at the start of sorted array [5,7,9,12], shifting elements one position right. How many existing elements must shift?","[]","4"],
  "CS-089": ["spreadsheet_mixed_reference_copy","$A2→$A3 and B$1→C$1; 6×4=24","C2 contains =$A2*B$1. Copy it to D3. A3=6, C1=4. What is D3?","[]","24"],
  "CS-090": ["spreadsheet_weighted_mean","(2×80+3×90+5×100)/10=93","A1:A3 contain weights 2,3,5; B1:B3 contain scores 80,90,100. Find =SUMPRODUCT(A1:A3,B1:B3)/SUM(A1:A3).","[]","93"],
  "CS-091": ["boolean_nand_truth_count","00,01,10 make NOT AND true","For Boolean A,B, how many of the four combinations make not (A and B) true?","[]","3"],
  "CS-092": ["bitwise_and_integer","1101₂ AND 0110₂=0100₂=4","What does print(13 & 6) print in Python?","[]","4"],
  "CS-093": ["sql_where_conjunction","(90,1) and (85,1) qualify","Table scores has (score,passed): (90,1),(80,0),(79,1),(85,1). How many rows does SELECT * FROM scores WHERE score>=80 AND passed=1 return?","[]","2"],
  "CS-094": ["sql_count_distinct_nonnull","A,B,C are distinct nonnull values","Table t has city: 'A','B','A',NULL,'C',NULL. What is SELECT COUNT(DISTINCT city) FROM t?","[]","3"],
  "CS-095": ["sql_having_group_count","Seller counts 2,1,3; two groups qualify","Table orders has seller_id: 1,1,2,3,3,3. How many rows does SELECT seller_id FROM orders GROUP BY seller_id HAVING COUNT(*)>=2 return?","[]","2"],
  "CS-096": ["sql_left_join_preserve_unmatched","2 matches +1 unmatched +1 match=4","Table pupils: id 1,2,3. Table results: pupil_id 1,1,3. How many rows does SELECT * FROM pupils p LEFT JOIN results r ON p.id=r.pupil_id return?","[]","4"],
  "CS-097": ["https_transport_security_scope","Validated TLS protects channel and authenticates server, not content truth","What does HTTPS provide with a correctly validated certificate and a normal TLS connection?","[\"All website claims are true\",\"Protected channel and server authentication\",\"The site collects no data\",\"Every downloaded file is safe\"]","Protected channel and server authentication"],
  "CS-098": ["database_least_privilege_read_only","Read schedule requires SELECT on necessary data only","An app reads lesson schedules from a database but never modifies them. What permissions should its account receive?","[\"Full administrator privileges\",\"DELETE on all tables\",\"SELECT only on required data\",\"Permission to reset all users' passwords\"]","SELECT only on required data"],
  "CS-099": ["ml_holdout_independent_evaluation","Hold out evaluation examples before training","A classification model is evaluated on the same examples used to train it. What gives a more useful evaluation?","[\"Measure only training accuracy again\",\"Delete every misclassified test example\",\"Select using final test results and call that test independent again\",\"Evaluate on data held out in advance\"]","Evaluate on data held out in advance"],
  "CS-100": ["ml_accuracy_vs_minority_recall","95/100 correct; zero of five rare events detected","A dataset has 95 normal and 5 rare events. A model always predicts normal. Which conclusion is correct?","[\"Accuracy 95%, but rare-class recall 0%\",\"Accuracy 100%\",\"The model detected every rare event\",\"Accuracy 5%\"]","Accuracy 95%, but rare-class recall 0%"],
  "R13-RW-001": ["main_idea_expanded_use","Science was the initial purpose; poetry, mathematics and history show broader use.","A town replaced several asphalt schoolyards with gardens. Teachers initially expected the gardens to serve mainly as science laboratories. However, students began using them to write poetry, measure plant growth in mathematics lessons, and study local history through traditional crops.\nWhich choice best states the main idea?","[\"Teachers stopped teaching science.\",\"Traditional crops grow only in schoolyards.\",\"School gardens proved useful across several subjects.\",\"Asphalt is necessary for mathematics.\"]","School gardens proved useful across several subjects."],
  "R13-RW-002": ["main_idea_process_visibility","Tool marks and changes reveal decisions hidden in completed works.","A museum began displaying unfinished sculptures alongside completed ones. Visitors could see the marks left by tools and the changes artists made during production. Curators hoped this arrangement would reveal artistic decisions normally invisible in finished works.\nWhat is the main idea?","[\"Displaying unfinished works can reveal the creative process.\",\"Unfinished sculptures are more valuable.\",\"Museums should remove completed art.\",\"Visitors prefer modern tools.\"]","Displaying unfinished works can reveal the creative process."],
  "R13-RW-003": ["main_idea_result_with_scope_limit","Moderate shade maximized growth in the tested seedlings; other species may differ.","In a hypothetical field study, researchers planted identical seedlings in plots with different amounts of shade. Moderate shade produced the greatest growth, while both deep shade and full sun produced smaller plants. The researchers cautioned that other species might respond differently.\nWhich choice best summarizes the finding?","[\"Moderate shade benefited the tested seedlings, but the result may not apply universally.\",\"All plants require deep shade.\",\"Sunlight always reduces growth.\",\"The study compared different species.\"]","Moderate shade benefited the tested seedlings, but the result may not apply universally."],
  "R13-RW-004": ["main_idea_complementary_sources","Documents supply dates and boundaries; interviews supply motives and social context.","A village archive digitized its records, yet volunteers continued interviewing older residents. Written documents recorded dates and property boundaries, whereas interviews revealed why families moved and how neighbors helped one another during difficult years.\nWhat is the main idea?","[\"Digital records make interviews unnecessary.\",\"Interviews are always more accurate than documents.\",\"Oral histories complement written records by providing social context.\",\"Property records are unreliable.\"]","Oral histories complement written records by providing social context."],
  "R13-RW-005": ["main_idea_flexible_multiuse","Movable furniture supports individual and group activities in one space.","A fictional library introduced movable furniture rather than building new rooms. Readers could arrange tables for individual study in the morning and group discussions in the afternoon. The change allowed the same space to serve different needs.\nWhich choice best states the main idea?","[\"Flexible furniture made a single space more versatile.\",\"Group study requires a new building.\",\"Readers disliked individual study.\",\"Furniture reduced library opening hours.\"]","Flexible furniture made a single space more versatile."],
  "R13-RW-006": ["evidence_direct_value_contrast","The narrator explicitly values restoring the old clock more than buying a replacement.","A student claims that the narrator values repairing objects more than replacing them. In an original fictional scene, the narrator examines a damaged clock that belonged to her grandfather.\nWhich quotation most directly supports the claim?","[\"The clock stood beside the window.\",\"I could have bought a new clock, but restoring this one mattered more to me.\",\"The window faced the garden.\",\"My grandfather owned several books.\"]","I could have bought a new clock, but restoring this one mattered more to me."],
  "R13-RW-007": ["evidence_public_private_contrast","Her public assurance is juxtaposed with private doubt.","A student argues that a fictional explorer was uncertain about her route despite appearing confident to others.\nWhich quotation most directly supports the argument?","[\"She assured the group that the path was correct, though privately she doubted the map.\",\"She packed two notebooks.\",\"Her companions carried water.\",\"The mountains were visible at sunrise.\"]","She assured the group that the path was correct, though privately she doubted the map."],
  "R13-RW-008": ["evidence_target_group_before_after","The previously quiet students' increased comments directly measure the proposed participation change.","A researcher proposes that a new classroom routine increases participation among students who rarely speak.\nWhich hypothetical finding most directly supports the proposal?","[\"The classroom walls were repainted.\",\"The most talkative students remained talkative.\",\"Previously quiet students contributed more comments after the routine began than before.\",\"The teacher used the same textbook.\"]","Previously quiet students contributed more comments after the routine began than before."],
  "R13-RW-009": ["evidence_explicit_intended_technique","The poet directly states that ordinary objects make abstract ideas tangible.","A student argues that a fictional poet deliberately uses ordinary objects to express abstract ideas.\nWhich quotation from an imagined interview best supports the argument?","[\"I publish a collection every few years.\",\"I sometimes write before breakfast.\",\"I use cups and doorways to make ideas such as absence and belonging tangible.\",\"My first notebook had a green cover.\"]","I use cups and doorways to make ideas such as absence and belonging tangible."],
  "R13-RW-010": ["evidence_compare_absolute_change","A gains 30, B gains 45, C gains 20 visits; B has the largest difference.","A hypothetical survey recorded weekly visits to three parks before and after new paths were installed. Park A: 120 before, 150 after. Park B: 90 before, 135 after. Park C: 200 before, 220 after.\nWhich claim is supported by the data?","[\"Park C had the largest increase.\",\"Park B had the largest absolute increase.\",\"Park A lost visitors.\",\"All parks gained exactly 30 visits.\"]","Park B had the largest absolute increase."],
  "R13-RW-011": ["evidence_compare_unit_rates","600/12=50, 900/20=45, 1200/30=40 lumens per watt; low is best.","In a hypothetical experiment, identical lamps were tested at three settings. Setting Low used 12 W and produced 600 lumens; Medium used 20 W and produced 900 lumens; High used 30 W and produced 1,200 lumens.\nWhich setting produced the most lumens per watt?","[\"High only\",\"Medium only\",\"Low only\",\"All three equally\"]","Low only"],
  "R13-RW-012": ["evidence_compare_proportions","20/80=25%, 60/120=50%, 30/100=30%; February leads.","A hypothetical archive cataloged 80 letters in January, 120 in February, and 100 in March. Of these, 20, 60, and 30 respectively were translated.\nWhich month had the highest proportion of translated letters?","[\"February\",\"January\",\"March\",\"All months had the same proportion.\"]","February"],
  "R13-RW-013": ["inference_context_dependent_choice","X leads in dry settings and Y in humid ones, so climate matters.","In a fictional experiment, a team compared two insulation materials. Material X performed better in dry conditions, while Y performed better in humid conditions. A contractor must choose a material for buildings in several climates.\nWhich inference is best supported?","[\"X is best everywhere.\",\"Humidity is irrelevant.\",\"Climate should be considered when choosing between the materials.\",\"Neither material provides insulation.\"]","Climate should be considered when choosing between the materials."],
  "R13-RW-014": ["inference_perspective_explains_difference","An organizer and late visitor experienced different aspects of the same festival.","A fictional historian found that two diaries described the same festival differently. One author helped organize the event; the other was a visitor who arrived late.\nWhich inference is most reasonable?","[\"The authors' different roles may help explain their accounts.\",\"One diary must be forged.\",\"The festival never occurred.\",\"Both authors had identical experiences.\"]","The authors' different roles may help explain their accounts."],
  "R13-RW-015": ["inference_candidate_factor_not_causation","Improvement appears in the notification-enabled group only; notifications may matter.","A hypothetical trial found that a reminder app improved task completion among users who enabled notifications, but no improvement was observed among users who disabled them.\nWhich inference is best supported?","[\"The app is ineffective for everyone.\",\"Notifications may be an important part of the app's observed benefit.\",\"All users enabled notifications.\",\"The trial proves notifications help every person.\"]","Notifications may be an important part of the app's observed benefit."],
  "R13-RW-016": ["inference_balancing_two_goals","Original expressions preserve associations; footnotes help readers interpret them.","A fictional translation project retained several local expressions in the original language and added explanations in footnotes. The editor said literal translations would lose their cultural associations.\nWhich inference is best supported?","[\"The editor opposed all translation.\",\"Footnotes were forbidden.\",\"The expressions had no cultural significance.\",\"The editor sought to preserve cultural meaning while helping readers understand.\"]","The editor sought to preserve cultural meaning while helping readers understand."],
  "R13-RW-017": ["context_word_repetition_to_check","Repeating identical experimental conditions is a check on a preliminary result; verify.","The researcher sought to ___ the preliminary result by repeating the experiment under identical conditions.\nWhich choice completes the text with the most precise word?","[\"verify\",\"conceal\",\"invent\",\"dismiss\"]","verify"],
  "R13-RW-018": ["context_word_cautious_commitment","Small pilots before full funding show caution rather than recklessness.","The committee adopted a ___ approach: it approved small pilot projects before committing funds to a full program.\nWhich choice is most precise?","[\"cautious\",\"reckless\",\"permanent\",\"irrelevant\"]","cautious"],
  "R13-RW-019": ["context_word_provisional_not_final","Incomplete records and rather than definitive point to tentative.","Because the surviving records are incomplete, the historian's conclusion is ___ rather than definitive.\nWhich choice is most precise?","[\"inevitable\",\"tentative\",\"unrelated\",\"exhaustive\"]","tentative"],
  "R13-RW-020": ["context_word_reduce_intensity","Reducing transmitted movement means dampening vibration.","The engineer redesigned the casing to ___ vibration, reducing the movement transmitted to nearby components.\nWhich choice is most precise?","[\"amplify\",\"document\",\"dampen\",\"imitate\"]","dampen"],
  "R13-RW-021": ["context_word_agree_on_findings","Both reports identify increased delays, so findings converge.","The two reports are not identical, but their central findings ___: both indicate that delays increased after the schedule changed.\nWhich choice is most precise?","[\"converge\",\"vanish\",\"conflict\",\"alternate\"]","converge"],
  "R13-RW-022": ["context_word_abstract_vs_concrete","A household example makes a nonconcrete mathematical idea accessible; abstract.","The author uses a familiar household example to make an otherwise ___ mathematical concept easier to understand.\nWhich choice is most precise?","[\"routine\",\"literal\",\"physical\",\"abstract\"]","abstract"],
  "R13-RW-023": ["context_word_limit_scope","Applies only under certain conditions means restrict its scope.","The new evidence did not overturn the theory, but it did ___ its scope by showing that the theory applies only under certain conditions.\nWhich choice is most precise?","[\"restrict\",\"celebrate\",\"duplicate\",\"restore\"]","restrict"],
  "R13-RW-024": ["purpose_investigate_observation","The soil test identifies a clay layer that may explain persistent wetness.","A gardener observed that one corner of her garden remained wet long after rain. She tested the soil there and discovered a dense clay layer beneath the surface. She then installed a drainage channel.\nWhat is the function of the second sentence?","[\"It introduces an unrelated topic.\",\"It rejects the initial observation.\",\"It explains how the gardener identified a possible cause.\",\"It describes the final repair.\"]","It explains how the gardener identified a possible cause."],
  "R13-RW-025": ["purpose_frame_contrast","The map versus traveler contrast frames the later discussion of personal diaries.","A fictional essay opens: 'A map can tell us where a road leads, but not what a traveler notices along the way.' The essay then discusses how personal diaries supplement geographic records.\nWhat is the main purpose of the opening sentence?","[\"To introduce a contrast between geographic and personal information\",\"To list types of roads\",\"To argue that maps are useless\",\"To define a technical surveying method\"]","To introduce a contrast between geographic and personal information"],
  "R13-RW-026": ["purpose_qualify_advantage_drawback","Higher manufacturing cost qualifies the energy advantage.","A hypothetical report describes a device that consumes less energy than its predecessor. The report adds, however, that the device costs twice as much to manufacture.\nWhat is the function of the second sentence?","[\"To demonstrate that energy use increased\",\"To qualify the initial advantage by introducing a drawback\",\"To explain the device's color\",\"To repeat the initial claim without change\"]","To qualify the initial advantage by introducing a drawback"],
  "R13-RW-027": ["purpose_explain_by_analogy","Comparing melody revision with paragraph editing clarifies revision through a parallel.","An original passage describes how a composer revises a melody repeatedly. It then compares the process to a writer editing a paragraph, emphasizing the selection and removal of details.\nWhy does the author introduce the comparison?","[\"To claim music and prose are identical\",\"To establish a historical date\",\"To clarify revision through a familiar parallel\",\"To criticize all writers\"]","To clarify revision through a familiar parallel"],
  "R13-RW-028": ["structure_proposal_setback_response","Promising design precedes a failed test and corrective modifications.","A fictional report first explains why a bridge design was considered promising, then describes a failed load test, and finally outlines modifications that addressed the failure.\nWhich choice best describes the structure?","[\"A chronological list of unrelated inventions\",\"A comparison of two biographies\",\"A conclusion followed by evidence against it\",\"An initial proposal, a setback, and a response\"]","An initial proposal, a setback, and a response"],
  "R13-RW-029": ["purpose_specific_example_before_generalization","A rewoven sleeve introduces general textile repair principles.","An original passage about textile repair begins with a detailed example of a torn sleeve being rewoven. It then explains the broader principles of matching fibers and preserving fabric strength.\nWhat is the role of the opening example?","[\"To provide a concrete instance before explaining general principles\",\"To prove all fabrics are identical\",\"To introduce a competing topic\",\"To present a conclusion unrelated to the rest\"]","To provide a concrete instance before explaining general principles"],
  "R13-RW-030": ["cross_text_alternative_priority","Text 2 favors frequency on existing routes over adding infrequent routes.","Text 1: A fictional planner argues that adding bus routes is the best way to improve public transport access. Text 2: Another planner argues that frequent service on existing routes matters more than adding routes that run rarely.\nHow would the author of Text 2 most likely respond to Text 1?","[\"By rejecting public transport entirely\",\"By agreeing that every new route is beneficial\",\"By discussing bicycle manufacturing\",\"By suggesting that service frequency should take priority over route expansion\"]","By suggesting that service frequency should take priority over route expansion"],
  "R13-RW-031": ["cross_text_agree_with_limitation","Both value access; Text 2 adds missing physical detail as a limitation.","Text 1: A fictional critic argues that digital archives increase access to historical documents. Text 2: A curator agrees that digitization helps readers but notes that digital images may omit physical details such as paper texture.\nWhich choice best describes the relationship between the texts?","[\"Text 2 rejects all archives.\",\"Text 2 claims digital images are always superior.\",\"Text 2 accepts the benefit while identifying a limitation.\",\"The texts address unrelated topics.\"]","Text 2 accepts the benefit while identifying a limitation."],
  "R13-RW-032": ["cross_text_shared_initial_position","Both endorse worked examples for beginners despite later differences.","Text 1: A fictional educator argues that beginners benefit from worked examples. Text 2: Another educator argues that examples are useful initially but should gradually be replaced with independent problem solving.\nWhat do both authors agree on?","[\"Beginners should never see examples.\",\"Independent practice is harmful.\",\"Worked examples can help learners at the beginning.\",\"Examples are unnecessary at every stage.\"]","Worked examples can help learners at the beginning."],
  "R13-RW-033": ["cross_text_add_contributing_factor","Text 2 accepts habitat loss but adds drought as a possible contributor.","Text 1: A fictional biologist attributes a population decline mainly to habitat loss. Text 2: Another biologist accepts that habitat loss contributed but argues that a recent drought also deserves investigation.\nHow does Text 2 develop the explanation in Text 1?","[\"It denies that the population declined.\",\"It adds a potential contributing factor.\",\"It changes the subject to urban planning.\",\"It proves drought was the sole cause.\"]","It adds a potential contributing factor."],
  "R13-RW-034": ["transition_contrast","Rain vulnerability contrasts with portability; however.","The first prototype was lightweight and easy to transport. ___, it could not withstand prolonged exposure to rain.\nWhich transition is most logical?","[\"However\",\"Similarly\",\"For example\",\"Therefore\"]","However"],
  "R13-RW-035": ["transition_consequence","The road closure necessitates rerouting; consequently.","The road was closed after heavy snowfall. ___, deliveries had to be rerouted through a neighboring town.\nWhich transition is most logical?","[\"Nevertheless\",\"In contrast\",\"Consequently\",\"For instance\"]","Consequently"],
  "R13-RW-036": ["transition_example","Crushed glass illustrates the general recyclable-material claim.","Several materials can be recycled into building products. ___, crushed glass can be incorporated into certain paving mixtures.\nWhich transition is most logical?","[\"Instead\",\"Nevertheless\",\"Conversely\",\"For example\"]","For example"],
  "R13-RW-037": ["transition_compare_difference","The two studies measure different outcomes; by contrast.","The first study measured reading speed. ___, the second study focused on how accurately participants recalled details.\nWhich transition is most logical?","[\"Therefore\",\"By contrast\",\"Specifically\",\"As a result\"]","By contrast"],
  "R13-RW-038": ["transition_additive","Lower energy use adds a second benefit; moreover.","The revised instrument is more accurate than the original. ___, it requires less energy to operate.\nWhich transition is most logical?","[\"Nonetheless\",\"Instead\",\"Conversely\",\"Moreover\"]","Moreover"],
  "R13-RW-039": ["transition_replacement","Redesign replaces abandonment; instead.","The team did not abandon the project after the failed test. ___, it redesigned the weakest component and tested the device again.\nWhich transition is most logical?","[\"Similarly\",\"For this reason alone\",\"Instead\",\"In conclusion\"]","Instead"],
  "R13-RW-040": ["synthesis_compare_dates","2018 precedes 2021 by three years; the comparison uses the requested opening dates.","Notes (fictional): The Luma archive opened in 2018. It contains 4,000 photographs. The River archive opened in 2021 and contains 2,500 photographs. Both are free to visitors.\nThe student wants to compare the opening dates. Which choice best uses the notes?","[\"Both archives are free.\",\"Luma contains 4,000 photographs.\",\"River contains fewer photographs.\",\"Luma opened three years before River.\"]","Luma opened three years before River."],
  "R13-RW-041": ["synthesis_shared_measurement_method","Hourly temperature measurement is the shared procedure, unlike sensor count.","Notes (fictional): Project Cedar used 12 sensors. Project Pine used 20 sensors. Both measured temperature hourly. Cedar ran for 30 days; Pine ran for 30 days.\nThe student wants to emphasize a similarity in measurement procedure. Which choice is best?","[\"Both projects measured temperature hourly.\",\"Pine used more sensors.\",\"Cedar used 12 sensors.\",\"Both projects were named after trees.\"]","Both projects measured temperature hourly."],
  "R13-RW-042": ["synthesis_select_subject_for_audience","Local birds are the mural's subject; dimensions and date do not answer that goal.","Notes (fictional): The artist Nara created a mural in 2019. It covers 80 square meters. It depicts local birds. It was painted on a community center.\nThe student wants to introduce the mural's subject to an audience unfamiliar with it. Which choice is best?","[\"Nara worked in 2019.\",\"Nara's mural depicts local birds.\",\"The mural covers 80 square meters.\",\"The community center has a wall.\"]","Nara's mural depicts local birds."],
  "R13-RW-043": ["synthesis_equal_performance_lower_cost","Both remove 92%, while Nova costs $25 versus $40; preserve equal performance.","Notes (fictional): The Atlas filter removes 92% of particles in a test. The Nova filter removes 92%. Atlas costs $40; Nova costs $25. Both have the same replacement interval.\nThe student wants to highlight Nova's cost advantage without implying better filtration. Which choice is best?","[\"Nova removes more particles than Atlas.\",\"Nova costs less than Atlas while removing the same percentage of particles in the test.\",\"Atlas costs less than Nova.\",\"Both filters remove all particles.\"]","Nova costs less than Atlas while removing the same percentage of particles in the test."],
  "R13-RW-044": ["synthesis_connect_purpose_mechanism","Free donated seeds are the mechanism for encouraging home gardening.","Notes (fictional): A library began a seed exchange in April. Residents donated seeds. Visitors could take seeds free of charge. The program aimed to encourage home gardening.\nThe student wants to explain the program's purpose and mechanism. Which choice is best?","[\"The exchange began in April.\",\"Residents visited the library.\",\"The library charged for seeds.\",\"To encourage home gardening, the library distributed donated seeds free of charge.\"]","To encourage home gardening, the library distributed donated seeds free of charge."],
  "R13-RW-045": ["synthesis_report_result_with_limit","23°C versus 27°C establishes the noon difference; no night data were collected.","Notes (fictional): A study compared two identical rooms. Room A had curtains; Room B did not. At noon, A was 23°C and B was 27°C. The study did not measure nighttime temperatures.\nThe student wants to report the result without overgeneralizing. Which choice is best?","[\"Curtains always lower temperatures by 4°C.\",\"Room A was cooler at noon in this comparison, but nighttime temperatures were not measured.\",\"Room B was colder all day.\",\"The study proved curtains work in every climate.\"]","Room A was cooler at noon in this comparison, but nighttime temperatures were not measured."],
  "R13-RW-046": ["boundary_semicolon_independent_clauses","Both sides can stand alone; the semicolon joins them.","The samples were stored in separate containers ___ each container was labeled with a unique code.\nWhich choice conforms to Standard English conventions?","[\",\",\"no punctuation\",\"and,\",\";\"]",";"],
  "R13-RW-047": ["boundary_colon_introductory_list","A complete clause introduces three categories; the colon signals the list.","The survey included three categories ___ transportation, housing, and education.\nWhich choice conforms to Standard English conventions?","[\":\",\";\",\", and\",\"no punctuation\"]",":"],
  "R13-RW-048": ["boundary_close_nonrestrictive_clause","The opening comma before which requires a closing comma after May.","The new telescope, which arrived in May ___ is now operational.\nWhich choice conforms to Standard English conventions?","[\";\",\":\",\"no punctuation\",\",\"]",","],
  "R13-RW-049": ["boundary_comma_introductory_dependent_clause","The long after-clause precedes the main clause and takes a comma.","After the technicians completed the detailed inspection of every component in the equipment ___ they restarted the system.\nWhich choice conforms to Standard English conventions?","[\";\",\",\",\":\",\"no punctuation\"]",","],
  "R13-RW-050": ["boundary_causal_subordination","Because makes the temperature clause a reason for freezing.","The pond froze overnight ___ the temperature had fallen well below zero.\nWhich choice conforms to Standard English conventions?","[\",\",\"because\",\"no punctuation\",\"because,\"]","because"],
  "R13-RW-051": ["boundary_semicolon_conjunctive_adverb","Nevertheless introduces a second independent clause; use semicolon before it.","The exhibit was small ___ nevertheless, it attracted many visitors.\nWhich choice conforms to Standard English conventions?","[\",\",\"no punctuation\",\"and;\",\";\"]",";"],
  "R13-RW-052": ["boundary_comma_series","The three coordinated predicates require a comma after introduction.","The writer revised the introduction ___ clarified the argument, and shortened the conclusion.\nWhich choice conforms to Standard English conventions?","[\";\",\",\",\":\",\"no punctuation\"]",","],
  "R13-RW-053": ["agreement_singular_head_with_modifier","Collection is the singular head, not manuscripts; is.","At present, the collection of rare manuscripts ___ stored in a temperature-controlled room.\nWhich choice conforms to Standard English conventions?","[\"are\",\"is\",\"have been\",\"were\"]","is"],
  "R13-RW-054": ["past_perfect_prior_event","Arranging the chairs preceded the guests' past arrival; had arranged.","By the time the guests arrived, the organizers ___ all the chairs.\nWhich choice conforms to Standard English conventions?","[\"will arrange\",\"arranges\",\"are arranging\",\"had arranged\"]","had arranged"],
  "R13-RW-055": ["plural_possessive_apostrophe","Two scientists own the shared workspace; apostrophe after plural s.","The laboratory belongs to two scientists. The ___ shared workspace contains several microscopes.\nWhich choice conforms to Standard English conventions?","[\"scientist's\",\"scientists\",\"scientists'\",\"scientist\"]","scientists'"],
  "R13-RW-056": ["parallel_coordinated_base_verbs","Add and divide share must; both are base forms.","To calculate the average, students must add the values and ___ the sum by the number of values.\nWhich choice conforms to Standard English conventions?","[\"dividing\",\"divided\",\"divides\",\"divide\"]","divide"],
  "R13-RW-057": ["modifier_logical_subject","The botanist can walk and notice leaves; the introductory modifier attaches to that subject.","Walking through the greenhouse, ___ noticed several damaged leaves.\nWhich choice conforms to Standard English conventions?","[\"several leaves\",\"the temperature\",\"the botanist\",\"a watering schedule\"]","the botanist"],
  "R13-RW-058": ["agreement_each_singular","Each is singular despite the plural of-phrase; has.","Each of the three instruments ___ a separate calibration certificate.\nWhich choice conforms to Standard English conventions?","[\"have\",\"having\",\"are having\",\"has\"]","has"],
  "R13-RW-059": ["comparison_that_singular_noun_substitute","That replaces accuracy so the comparison is between two accuracies.","The researchers compared the accuracy of the new device with ___ of the earlier model.\nWhich choice conforms to Standard English conventions?","[\"those\",\"that\",\"they\",\"itself\"]","that"],
  "R13-RW-060": ["relative_quantifier_of_which","Both of which refers to two methods and introduces the relative clause.","The report describes two methods, both of ___ require careful temperature control.\nWhich choice conforms to Standard English conventions?","[\"them\",\"that\",\"who\",\"which\"]","which"],
  "R13-RW-061": ["inference_association_not_causal_attribution","Sensors near bridges record more noise, but its sources were not measured.","In a hypothetical study, researchers placed identical sound sensors at several locations along a river. Sensors near bridges recorded more noise than those farther away. The researchers did not measure the sources of the noise.\nWhich conclusion is best supported?","[\"Noise levels differed by location, but the cause was not established.\",\"Traffic on bridges caused all recorded noise.\",\"The sensors near bridges were defective.\",\"The river was silent away from bridges.\"]","Noise levels differed by location, but the cause was not established."],
  "R13-RW-062": ["context_word_shorten_preserve_content","Removing repetitions while retaining arguments means condense.","The editor asked the author to ___ the chapter by removing repetitions while preserving every essential argument.\nWhich choice completes the text with the most logical and precise word?","[\"contradict\",\"expand\",\"condense\",\"conceal\"]","condense"],
  "R13-RW-063": ["transition_consequence","Cancellation left the team without required printed maps, so downloading replacements is a consequence; consequently.","The research team planned to use printed maps during the expedition. The printing service canceled the order, leaving the team without the maps it needed. ___, the team downloaded digital maps as replacements before departure.\nWhich choice completes the text with the most logical transition?","[\"For example\",\"Consequently\",\"By contrast\",\"Similarly\"]","Consequently"],
  "R13-RW-064": ["boundary_colon_explanatory_clause","The second clause specifies the one change announced by the complete first clause.","The team made one change to its original plan ___ it moved the test to an indoor facility.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\",\",\" and,\",\" because;\",\":\"]",":"],
  "R13-RW-065": ["main_idea_expanded_use","Tool sharing, recipes and childcare expand the garden's original food-production purpose.","A community garden began as a project to grow vegetables. After several seasons, its organizers noticed that neighbors were also exchanging tools, sharing recipes, and arranging childcare. They now measure success by both harvests and relationships.\nWhich choice best states the main idea of the text?","[\"The garden stopped producing vegetables.\",\"The organizers initially wanted to arrange childcare.\",\"The garden developed social benefits in addition to producing food.\",\"The garden's harvest declined each season.\"]","The garden developed social benefits in addition to producing food."],
  "R13-RW-066": ["inference_observed_association","The afternoon-side seedlings wilt more often on hot days; the data support that association.","Identical pots of seedlings were placed beside two windows. One received morning light, the other afternoon light. The seedlings grew to similar heights, but leaves on the afternoon side wilted more often on hot days.\nWhich inference is best supported?","[\"Morning light prevented all plant stress.\",\"Afternoon light caused faster growth.\",\"Afternoon conditions were associated with more frequent wilting on hot days.\",\"The seedlings belonged to different species.\"]","Afternoon conditions were associated with more frequent wilting on hot days."],
  "R13-RW-067": ["evidence_compare_minimum_metric","Lower temperature drop is better; wool's 3°C is less than 4°C and 7°C.","A workshop tested three insulation samples of equal thickness. Temperature drops after 30 minutes were: cork, 4°C; wool, 3°C; felt, 7°C. A smaller drop indicates better insulation under the tested conditions.\nWhich choice best uses the data to support a claim?","[\"Wool performed best among the three samples in this test.\",\"Felt performed best because 7 is largest.\",\"Cork and wool had identical results.\",\"Wool is the best insulation in all buildings.\"]","Wool performed best among the three samples in this test."],
  "R13-RW-068": ["inference_two_outcomes_with_scope","Reported understanding increased while visit length remained similar.","A museum replaced dense labels with short summaries and optional detailed panels. Visitors spent roughly the same total time in the gallery, but a larger share reported understanding its central theme after the change.\nWhich conclusion is best supported?","[\"All visitors read every detailed panel.\",\"The new labels made visits shorter.\",\"The new labels were associated with improved reported understanding without longer visits.\",\"Visitors learned twice as many historical facts.\"]","The new labels were associated with improved reported understanding without longer visits."],
  "R13-RW-069": ["main_idea_multi_criterion_evaluation","The team weighs maintenance and affordability alongside filtration.","Engineers designed a water filter using locally available clay. Its performance was slightly below that of imported filters, but repairs were much cheaper. The team evaluated filtration alongside maintenance and affordability.\nWhich choice best describes the team's approach?","[\"It considered performance irrelevant.\",\"It aimed to make imported filters cheaper.\",\"It considered practical long-term factors as well as filtration performance.\",\"It found the local filter superior on every metric.\"]","It considered practical long-term factors as well as filtration performance."],
  "R13-RW-070": ["context_word_fine_detail","Slight ink variations and small corrections are subtle details.","The curator preserved the ___ details of handwritten letters, including slight variations in ink color and small corrections, because these features revealed how the author revised drafts.\nWhich choice completes the text with the most logical and precise word?","[\"subtle\",\"unrelated\",\"uniform\",\"imaginary\"]","subtle"],
  "R13-RW-071": ["purpose_revision_triggering_discovery","The underground segment contradicts the prior map and explains its update.","For decades, a town map showed a stream flowing directly into a lake. A recent survey, however, revealed that part of the stream travels underground before reaching the lake. The updated map includes that hidden segment.\nWhat is the main function of the second sentence?","[\"It describes a method for printing maps.\",\"It explains why the lake was created.\",\"It presents a discovery requiring revision of an earlier representation.\",\"It confirms that the old map was completely accurate.\"]","It presents a discovery requiring revision of an earlier representation."],
  "R13-RW-072": ["cross_text_agree_with_conditions","Text 2 agrees about seating and specifies level paths and varied mobility needs.","Text 1: A designer argues that adding benches to busy streets encourages walking by providing places to rest. Text 2: An accessibility researcher agrees that seating matters but notes that benches must be near level paths and accommodate people with different mobility needs.\nHow would the author of Text 2 most likely respond to Text 1?","[\"By agreeing with the idea while adding conditions for effective seating.\",\"By denying that seating has any benefit.\",\"By arguing that benches should replace all paths.\",\"By claiming that only athletes need benches.\"]","By agreeing with the idea while adding conditions for effective seating."],
  "R13-RW-073": ["context_word_provisional_not_final","One rice variety and planned further trials indicate tentative conclusions.","Because the initial experiment used only one variety of rice, scientists described their conclusions as ___ and planned trials with additional varieties before making broader claims.\nWhich choice completes the text with the most logical and precise word?","[\"tentative\",\"inevitable\",\"exhaustive\",\"irreversible\"]","tentative"],
  "R13-RW-074": ["purpose_example_specific_application","The merchant illustrates an economic use of postal materials.","A historian explains that early postal services carried private letters, price lists, and newspapers. She then describes a merchant who relied on these materials to compare prices in distant towns.\nWhat is the primary purpose of the merchant example?","[\"To prove that merchants invented postal services.\",\"To show that private letters were prohibited.\",\"To argue that newspapers cost more than goods.\",\"To illustrate an economic use of materials carried by postal services.\"]","To illustrate an economic use of materials carried by postal services."],
  "R13-RW-075": ["transition_contrast","Cracks from cooling contrast with resistance to heat; however.","A ceramic coating resisted high temperatures during laboratory tests. ___, repeated rapid cooling caused tiny cracks to develop.\nWhich choice completes the text with the most logical transition?","[\"However\",\"Therefore\",\"Similarly\",\"For example\"]","However"],
  "R13-RW-076": ["synthesis_explain_choice_rationale","Less supplemental watering is the relevant reason for choosing native plants.","Notes: The Green Roof Project started in 2018. It installed native plants on six school roofs. Native plants generally require less supplemental watering than many nonnative plants. The goal is to emphasize why native plants were chosen.\nWhich choice most effectively uses relevant information from the notes?","[\"The project began in 2018.\",\"Six school roofs received plants.\",\"School roofs were the locations of the project.\",\"The project chose native plants, which generally require less supplemental watering than many nonnative plants.\"]","The project chose native plants, which generally require less supplemental watering than many nonnative plants."],
  "R13-RW-077": ["transition_consequence","Moving to higher ground reduced flood closures; as a result.","The original route followed the river and often flooded in spring. The council moved the route onto higher ground. ___, spring closures became less frequent.\nWhich choice completes the text with the most logical transition?","[\"Nevertheless\",\"Meanwhile\",\"In contrast\",\"As a result\"]","As a result"],
  "R13-RW-078": ["synthesis_controlled_comparison_no_cause","19−12=7 more observed species with equal survey duration; no tree causation claim.","Notes: Lina recorded 12 bird species in Park A and 19 in Park B on the same morning. Park B had more mature trees. Both parks were surveyed for 40 minutes. The goal is to compare observed species counts without claiming a cause.\nWhich choice most effectively uses relevant information from the notes?","[\"More trees caused seven additional species to appear in Park B.\",\"During equal-length surveys, Lina recorded seven more bird species in Park B than in Park A.\",\"Lina visited two parks that morning.\",\"Park A had more species than Park B.\"]","During equal-length surveys, Lina recorded seven more bird species in Park B than in Park A."],
  "R13-RW-079": ["transition_additive","Remote comparison adds another benefit of digitization; moreover.","The archive's digitization project made rare manuscripts accessible from home. ___, it allows researchers to compare versions without traveling between libraries.\nWhich choice completes the text with the most logical transition?","[\"Instead\",\"Nevertheless\",\"Previously\",\"Moreover\"]","Moreover"],
  "R13-RW-080": ["agreement_singular_head_with_modifier","Collection is singular regardless of the plural maps and villages; is.","The collection of maps from several remote villages ___ stored in a climate-controlled room.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\"are\",\"is\",\"were\",\"have been\"]","is"],
  "R13-RW-081": ["boundary_semicolon_independent_clauses","Incomplete data and postponement form two independent clauses.","The data were incomplete___ the team postponed the analysis until the next day.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\",\",\";\",\" and;\",\" because,\"]",";"],
  "R13-RW-082": ["modifier_logical_subject","Researchers both checked instruments and began measuring.","Having checked the instruments carefully, ___ began the field measurements.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\"the measurements\",\"the instruments\",\"the weather\",\"the researchers\"]","the researchers"],
  "R13-RW-083": ["relative_nonrestrictive_which","Commas mark a nonrestrictive clause referring to proposal; which.","The engineer's proposal, ___ included a detailed cost estimate, was approved at the meeting.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\"that\",\"which\",\"who\",\"where\"]","which"],
  "R13-RW-084": ["parallel_coordinated_base_verbs","Improve, reduce and strengthen share the initial infinitive marker.","The training program aims to improve accuracy, reduce waste, and ___ communication among team members.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\"strengthening\",\"strengthen\",\"strengthened\",\"strengthens\"]","strengthen"],
  "R13-RW-085": ["evidence_direct_controlled_contrast","Identical pale models and constant viewing distance, lighting and search time isolate background color; fewer detections on pale rocks support the hypothesis.","Researchers studying a fictional island hypothesize that pale lizards are harder to detect when their skin matches the rocks beneath them. To test the effect of background color, the researchers place identical pale lizard models on pale and dark rocks.\nWhich finding would most directly support the claim that background matching reduces detection?","[\"Observers spotted fewer models on pale rocks, but those rocks were farther away.\",\"Observers spent less time searching pale rocks than dark rocks.\",\"Observers found models on both backgrounds equally easy to detect.\",\"With viewing distance, lighting, and search time held constant, observers spotted fewer models on pale rocks than on dark rocks.\"]","With viewing distance, lighting, and search time held constant, observers spotted fewer models on pale rocks than on dark rocks."],
  "R13-RW-086": ["inference_departure_from_usual_process","Receiving lyrics first reverses her usual melody-first workflow.","A composer normally writes melodies before lyrics. For one commission, however, she received a completed poem and built the music around its rhythm. She later described the experience as a useful challenge.\nWhich inference is best supported?","[\"She no longer writes melodies first.\",\"The commission required a departure from her usual working process.\",\"She disliked the poem.\",\"She wrote the poem herself.\"]","The commission required a departure from her usual working process."],
  "R13-RW-087": ["evidence_evaluate_constant_proportion","120/600=150/750=180/900=20%; the claimed share increase is unsupported.","A mock transit survey recorded trips by bicycle: April, 120; May, 150; June, 180. Total trips were 600 in April, 750 in May, and 900 in June. A student claims that bicycle use increased as a share of all trips.\nWhich choice best evaluates the claim?","[\"The share rose because bicycle counts increased.\",\"The share stayed at 20% in each month, so the claim is not supported.\",\"The share fell to 10% in June.\",\"The share was highest in May.\"]","The share stayed at 20% in each month, so the claim is not supported."],
  "R13-RW-088": ["main_idea_expanded_use","Outdoor lessons were the initial purpose; reading and discussion reveal flexible additional uses.","An architect initially designed a school courtyard for outdoor lessons. Teachers later found that the sheltered corners also supported quiet reading and small-group discussion. Rather than assigning every corner a single purpose, the architect kept the space adaptable.\nWhich choice best states the main idea?","[\"The architect prohibited quiet reading.\",\"The teachers rejected outdoor instruction.\",\"Every corner was assigned a permanent function.\",\"The courtyard's flexible design accommodated uses beyond its original purpose.\"]","The courtyard's flexible design accommodated uses beyond its original purpose."],
  "R13-RW-089": ["inference_observed_association","Equal total study time and better delayed recall in the distributed group support a trial-limited association.","In a classroom trial, two groups practiced the same vocabulary for the same total time. One studied in a single session; the other studied in three short sessions on different days. A week later, the second group recalled more words on average.\nWhich conclusion is most directly supported?","[\"Every student in the second group recalled every word.\",\"Distributed practice was associated with better average delayed recall in this trial.\",\"The second group studied for more total time.\",\"Distributed practice always guarantees perfect recall.\"]","Distributed practice was associated with better average delayed recall in this trial."],
  "R13-RW-090": ["context_word_avoid_waste","Using scraps to minimize materials reflects a frugal approach.","To avoid unnecessary material use, the workshop adopted a ___ approach, cutting each component from scraps whenever possible.\nWhich choice completes the text with the most logical and precise word?","[\"extravagant\",\"frugal\",\"random\",\"temporary\"]","frugal"],
  "R13-RW-091": ["context_word_improve_existing_theory","Accounting for more observations without replacing the theory means refine.","The researcher did not intend to replace the existing theory. Instead, she sought to ___ it by accounting for several observations that the earlier version could not explain.\nWhich choice completes the text with the most logical and precise word?","[\"discard\",\"conceal\",\"imitate\",\"refine\"]","refine"],
  "R13-RW-092": ["purpose_counterexample_to_assumption","A story beginning with its ending contradicts the chronological-order assumption.","Some readers assume that a short story must present events in chronological order. Consider a story that opens with its ending and then gradually reveals earlier events. Such an arrangement can create suspense by making readers ask how the ending came about.\nWhat is the function of the second sentence?","[\"It defines the term reader.\",\"It introduces a counterexample to the assumption in the first sentence.\",\"It proves that chronological stories cannot create suspense.\",\"It concludes that endings should be omitted.\"]","It introduces a counterexample to the assumption in the first sentence."],
  "R13-RW-093": ["cross_text_context_dependent_alternative","Text 2 accepts shade benefits but proposes structures where sidewalks are narrow.","Text 1: A city planner recommends planting street trees to reduce summer heat. Text 2: An engineer notes that trees can provide shade but argues that narrow sidewalks may require alternatives such as lightweight shade structures.\nHow would the author of Text 2 most likely respond to Text 1?","[\"By denying that shade can reduce heat exposure.\",\"By arguing that all trees should be removed.\",\"By claiming that every sidewalk is wide enough for trees.\",\"By accepting the benefit of shade while suggesting a context-dependent alternative.\"]","By accepting the benefit of shade while suggesting a context-dependent alternative."],
  "R13-RW-094": ["context_word_divergent_evidence","One trial improves and the other shows no change; evidence is mixed.","The committee postponed its final recommendation because the evidence from the two trials was ___: one showed a clear improvement, while the other showed no measurable change.\nWhich choice completes the text with the most logical and precise word?","[\"conclusive\",\"identical\",\"irrelevant\",\"mixed\"]","mixed"],
  "R13-RW-095": ["transition_consequence","Combining components reduces assembly steps; consequently.","The first prototype required six separate components. The revised version combines several functions into one part. ___, assembly now requires fewer steps.\nWhich choice completes the text with the most logical transition?","[\"Consequently\",\"Nevertheless\",\"For instance\",\"Previously\"]","Consequently"],
  "R13-RW-096": ["synthesis_select_community_contribution","Residents supplied recycled ceramic pieces; this directly answers the participation goal.","Notes: Artist Mira created a mural in 2021. It spans 18 meters. It uses recycled ceramic pieces collected from residents. The student's goal is to emphasize community participation in creating the mural.\nWhich choice most effectively uses relevant information from the notes?","[\"Residents contributed recycled ceramic pieces for Mira's mural.\",\"Mira created the mural in 2021.\",\"The mural spans 18 meters.\",\"Mira is an artist who creates murals.\"]","Residents contributed recycled ceramic pieces for Mira's mural."],
  "R13-RW-097": ["transition_example","Herons exemplify the pond's water birds.","The pond attracts several species of water birds. ___, herons often stand along its shallow eastern edge while searching for fish.\nWhich choice completes the text with the most logical transition?","[\"In contrast\",\"As a result\",\"For example\",\"Instead\"]","For example"],
  "R13-RW-098": ["synthesis_tradeoff_comparison","Y weighs 1.8 versus 2.4 kg but lasts 6 versus 8 hours; preserve both sides.","Notes: Model X weighs 2.4 kg and lasts 8 hours per charge. Model Y weighs 1.8 kg and lasts 6 hours per charge. Both were tested using the same procedure. The goal is to explain a trade-off between portability and battery life.\nWhich choice most effectively uses relevant information from the notes?","[\"Model Y is lighter than X but has a shorter battery life under the same test conditions.\",\"Model X weighs 2.4 kg.\",\"Model Y is lighter and lasts longer than X.\",\"Both models were tested using the same procedure.\"]","Model Y is lighter than X but has a shorter battery life under the same test conditions."],
  "R13-RW-099": ["transition_final_sequence_step","After documentation and removal, fitting replacements is the final listed step.","The restoration team first documented every damaged tile. It then removed the unstable sections. ___, the team fitted replacement tiles into the cleared spaces.\nWhich choice completes the text with the most logical transition?","[\"Finally\",\"Similarly\",\"Nevertheless\",\"For example\"]","Finally"],
  "R13-RW-100": ["agreement_singular_head_with_modifier","Route is singular; the relative clause does not alter its agreement with is.","The only route that avoids both damaged bridges ___ suitable for heavy vehicles under the current restrictions.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\"are\",\"were\",\"is\",\"have been\"]","is"],
  "R13-RW-101": ["boundary_colon_explanatory_phrase","The complete clause introduces the remaining objective; the infinitive phrase specifies it.","The expedition had one remaining objective___ to measure the depth of the lake.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\", and\",\";\",\":\",\" because\"]",":"],
  "R13-RW-102": ["past_perfect_prior_event","The crew was already packing tools at the past arrival because inspection had been completed earlier; had finished.","When the train arrived at the station yesterday, the maintenance crew was already packing away its tools because it ___ the track inspection.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\"had finished\",\"has finished\",\"will finish\",\"finishes\"]","had finished"],
  "R13-RW-103": ["boundary_comma_introductory_dependent_clause","Although introduces a dependent clause before the independent southern-trail clause.","Although the northern trail was closed for repairs___ the southern trail remained accessible.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\";\",\":\",\",\",\".\"]",","],
  "R13-RW-104": ["comparison_that_singular_noun_substitute","That substitutes for growth rate to compare like quantities.","The researcher compared the growth rate of the young trees with ___ of the mature trees.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\"those\",\"them\",\"that\",\"its\"]","that"],
  "R13-RW-105": ["evidence_direct_value_contrast","The quotation says no price can replace the grandfather memory, directly supporting personal over market value.","In an original story, a clockmaker refuses to sell a family clock even when a collector offers a large sum. A student claims that the clock's personal significance outweighs its market value for the clockmaker.\nWhich choice best supports the claim?","[\"The clockmaker says, 'My grandfather taught me to repair it; no price can replace that memory.'\",\"The collector arrives at noon.\",\"The clock has a brass mechanism.\",\"The shop has three other clocks.\"]","The clockmaker says, 'My grandfather taught me to repair it; no price can replace that memory.'"],
  "R13-RW-106": ["evidence_evaluate_relative_decrease","(48−30)/48=18/48=0.375, or 37.5%; the claim is supported.","A fictional farm measured water consumption per kilogram of tomatoes: Method K, 48 liters; Method L, 36 liters; Method M, 30 liters. A student claims that M uses 37.5% less water per kilogram than K.\nWhich choice best evaluates the claim?","[\"The claim is supported because (48−30)/48 = 0.375.\",\"The claim is unsupported because the difference is 18 liters, not 37.5 liters.\",\"The claim is unsupported because 30/48 = 0.625.\",\"The claim is supported because 48/30 = 1.6.\"]","The claim is supported because (48−30)/48 = 0.375."],
  "R13-RW-107": ["inference_evidence_consistent_not_proof","The rare shared error supports a possible common source, not a unique copying history.","A fictional research team examined two copies of an ancient text. Both share a rare spelling error in the same sentence, but each has other unique errors. The team suggests that the copies may derive from a shared earlier version.\nWhich conclusion is best supported?","[\"One copy must have been made directly from the other.\",\"Both copies were written by the same person.\",\"The unique errors prove the texts are unrelated.\",\"The shared error is consistent with a common source, though it does not establish the exact copying history.\"]","The shared error is consistent with a common source, though it does not establish the exact copying history."],
  "R13-RW-108": ["main_idea_multi_criterion_evaluation","Load per gram evaluates strength relative to material rather than strength alone.","A teacher asked students to build paper bridges. Some bridges held heavy loads but used much paper; others held lighter loads with very little paper. The class then compared load capacity per gram of material rather than judging capacity alone.\nWhich choice best states the main idea?","[\"The class adopted an efficiency measure that accounts for both strength and material use.\",\"The class decided that all heavy bridges were weak.\",\"The teacher required every bridge to use the same paper mass.\",\"The students stopped testing load capacity.\"]","The class adopted an efficiency measure that accounts for both strength and material use."],
  "R13-RW-109": ["context_word_limit_scope","Staff shortage limits the planned survey from twelve valleys to three; restrict.","The scientist had planned to survey twelve valleys, but a shortage of field staff forced her to ___ the study to three valleys.\nWhich choice completes the text with the most logical and precise word?","[\"restrict\",\"expand\",\"obscure\",\"duplicate\"]","restrict"],
  "R13-RW-110": ["purpose_familiar_example_before_abstract_test","Listening through a door connects sound transmission to experience before the experiment.","A report explains that sound travels through solid materials. It then asks readers to imagine listening through a closed wooden door before describing an experiment with vibration sensors.\nWhat is the primary function of the imagined scenario?","[\"To replace the experiment with a personal opinion.\",\"To argue that wood blocks all sound.\",\"To provide the final numerical results.\",\"To connect an abstract principle to a familiar experience before presenting an experiment.\"]","To connect an abstract principle to a familiar experience before presenting an experiment."],
  "R13-RW-111": ["cross_text_opposing_evaluations","The same unresolved ending is a strength for one critic and a weakness for the other.","Text 1: A critic argues that a novel's unresolved ending invites readers to form their own interpretations. Text 2: Another critic argues that the same ending weakens the novel because earlier clues promise a clear resolution.\nHow do the authors differ in their assessments?","[\"They disagree about whether the novel has an unresolved ending.\",\"Both argue that the ending is the novel's main weakness.\",\"Both claim that earlier clues are absent.\",\"They disagree about whether the unresolved ending is a strength or a weakness.\"]","They disagree about whether the unresolved ending is a strength or a weakness."],
  "R13-RW-112": ["context_word_temporary_responsibility","A loan entails temporary care and possession, not ownership; custody.","The museum did not own the sculpture. It held the work on loan and was responsible for its temporary ___ until the owner requested its return.\nWhich choice completes the text with the most logical and precise word?","[\"authorship\",\"custody\",\"fabrication\",\"ownership\"]","custody"],
  "R13-RW-113": ["synthesis_percentage_point_difference","98/100=98% and 91/100=91%; difference is seven percentage points.","Notes: In a fictional study, a sensor was tested at 10°C and 30°C. At 10°C it recorded 98 of 100 events; at 30°C it recorded 91 of 100. The goal is to compare detection rates in percentage points.\nWhich choice most effectively uses the notes?","[\"The detection rate was 7% higher relative to the rate at 30°C.\",\"The sensor recorded 189 events in total.\",\"The detection rate at 30°C was 98%.\",\"The detection rate at 10°C was seven percentage points higher than at 30°C.\"]","The detection rate at 10°C was seven percentage points higher than at 30°C."],
  "R13-RW-114": ["transition_replacement","The sheltered laboratory replaced the outdoor plan; instead.","The team initially planned to compare the two materials outdoors, but strong winds made the equipment unstable. ___, the researchers performed the comparison in a sheltered laboratory.\nWhich choice completes the text with the most logical transition?","[\"Likewise\",\"Instead\",\"For example\",\"Earlier\"]","Instead"],
  "R13-RW-115": ["synthesis_contrast_two_metrics","Atlas has greater area (12 vs 8), but Orin has greater depth (7 vs 4).","Notes: The fictional Lake Atlas is 12 km². Lake Orin is 8 km². Atlas has an average depth of 4 m, Orin of 7 m. The goal is to introduce both lakes and emphasize that greater surface area does not imply greater average depth.\nWhich choice most effectively uses the notes?","[\"Lake Atlas covers 12 km² and Lake Orin covers 8 km².\",\"Lake Atlas has a larger surface area than Lake Orin, yet Orin is deeper on average.\",\"Lake Orin has an average depth of 7 m.\",\"Lake Atlas is both larger in area and deeper on average.\"]","Lake Atlas has a larger surface area than Lake Orin, yet Orin is deeper on average."],
  "R13-RW-116": ["transition_contrast","Shared reporting units contrast with different instruments; however.","The two studies used different instruments to measure rainfall. Both, ___, reported their results in millimeters, allowing readers to compare the reported totals directly.\nWhich choice completes the text with the most logical transition?","[\"therefore\",\"for instance\",\"however\",\"previously\"]","however"],
  "R13-RW-117": ["plural_possessive_apostrophe","Two architects jointly own the studio; architects'.","The two architects jointly own a workshop. The ___ shared studio contains models of their buildings.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\"architect's\",\"architects\",\"architects'\",\"architects's\"]","architects'"],
  "R13-RW-118": ["boundary_comma_series","Practical, flexible, and inexpensive form a three-adjective series.","The director described the revised plan as practical___ flexible, and inexpensive.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\";\",\",\",\":\",\".\"]",","],
  "R13-RW-119": ["agreement_plural_subject_with_interruption","Reports is plural; each based on a survey is parenthetical, so reach.","The two reports, each based on a separate survey, ___ the same conclusion about weekend travel patterns.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\"reaches\",\"has reached\",\"reach\",\"is reaching\"]","reach"],
  "R13-RW-120": ["boundary_semicolon_conjunctive_adverb","However links two independent clauses; use a semicolon before however.","The prototype passed the strength test___ however, it failed the durability test.\nWhich choice completes the text so that it conforms to the conventions of Standard English?","[\",\",\" and,\",\";\",\" because\"]",";"],
  "R13-EF-041": ["sufficient_quantity_enough","Everyone can sit, so enough chairs expresses sufficient quantity.","There are ___ chairs in the hall, so everyone can sit.","","enough"],
  "R13-EF-042": ["negative_imperative_do_not","A negative command uses don't plus the base verb touch.","The sign says: '___ touch the wet paint.'","","Don't"],
  "R13-EF-043": ["frequency_adverb_before_main_verb","Always normally precedes the lexical verb drinks in neutral word order.","Which sentence uses the usual neutral word order?","","She always drinks tea."],
  "R13-EF-044": ["past_progressive_background_action","At the specified past time the plural children were midway through eating; were eating.","At 8 p.m. yesterday, the children ___ dinner; they were halfway through the meal.","","were eating"],
  "R13-EF-045": ["comparative_short_adjective","Shorter is the regular comparative of short before than.","This route is ___ than the old one; it takes 15 minutes less.","","shorter"],
  "R13-EF-046": ["modal_permission","The rule permits borrowing; may expresses permission.","The library rules allow visitors to borrow one laptop. Visitors ___ borrow a laptop.","","may"],
  "R13-EF-047": ["relative_person_subject","Who is the subject of designed and refers to the engineer.","The engineer ___ designed the bridge received an award.","","who"],
  "R13-EF-048": ["used_to_discontinued_habit","The former recurring action no longer happens; used to plus base play.","He ___ play football every weekend, but he no longer plays.","","used to"],
  "R13-EF-049": ["reported_question_backshift_statement_order","The requested backshift changes did put to had put; embedded question uses I had put.","Mira asked me where ___ the key. (Report her question 'Where did you put the key?' with standard backshift.)","","I had put"],
  "R13-EF-050": ["wish_past_regret","The missed train is a past regret; wish plus past perfect had left.","I missed the train because I left late. I wish I ___ earlier.","","had left"],
  "R13-EF-051": ["negative_adverb_present_perfect_inversion","Fronted never before requires have before I, followed by seen.","Never before ___ such a detailed explanation. (Use present perfect.)","","have I seen"],
  "R13-EF-052": ["reduced_passive_relative_clause","Stored reduces documents that were stored; the documents receive the action.","The documents ___ in the archive yesterday are now available online.","","stored"],
  "R13-EF-053": ["demonstrative_near_singular","One nearby pencil takes this, not plural these or distant those.","Pointing to one pencil beside her, Aida says: '___ pencil is mine.'","","This"],
  "R13-EF-054": ["existential_there_plural_agreement","Three cups is plural; existential there are introduces them.","___ three empty cups on the kitchen shelf.","","There are"],
  "R13-EF-055": ["how_much_uncountable_quantity","Rice is a mass noun here; how much asks its quantity.","How ___ rice do we need for four people?","","much"],
  "R13-EF-056": ["future_time_clause_present_simple","As soon as introduces a future time clause with present arrives, not will arrive.","As soon as the bus ___, we will get on.","","arrives"],
  "R13-EF-057": ["reflexive_singular_they","Each student refers back to the same person; gender-neutral singular they permits themselves.","Each student must introduce ___ to the group. Use a gender-neutral reflexive pronoun.","","themselves"],
  "R13-EF-058": ["causative_have_object_past_participle","The technician performed the repair; had + object + repaired expresses arranged service.","A technician fixed my laptop yesterday; I did not fix it myself. I had my laptop ___ yesterday.","","repaired"],
  "R13-EF-059": ["mixed_conditional_past_cause_present_result","Past acceptance would change the present living situation; would be living.","If I had accepted that job last year, I ___ in Berlin now.","","would be living"],
  "R13-EF-060": ["whether_alternative_embedded_clause","Renewed or withdrawn presents two alternatives; whether introduces the unresolved choice.","The committee has not yet decided ___ the funding should be renewed or withdrawn.","","whether"],
  "R13-EF-061": ["singular_noun_possessive_apostrophe","One boy owns the bicycle; singular possessive is boy's.","This is the bicycle that belongs to one boy. It is the ___ bicycle.","","boy's"],
  "R13-EF-062": ["place_preposition_between","The bakery has the bank and library on opposite sides; between.","The bank is on one side of the bakery and the library is on the other. The bakery is ___ the bank and the library.","","between"],
  "R13-EF-063": ["be_short_answer_plural_affirmative","The yes answer repeats are with plural doors replaced by they.","Are the classroom doors locked? — Yes, ___.","","they are"],
  "R13-EF-064": ["too_adjective_excess","The weight prevents lifting; too heavy expresses excessive degree.","The box weighs 40 kg. I cannot lift it alone: it is ___ heavy for me to lift.","","too"],
  "R13-EF-065": ["as_adjective_as_equality","Both ropes are exactly equal in length; as long as.","The red rope and the blue rope are both exactly 5 metres long. The red rope is ___ the blue rope.","","as long as"],
  "R13-EF-066": ["past_simple_did_question_base_verb","Did marks finished past time; write remains in the base form.","Which question correctly asks about a finished action yesterday?","","Did she write the email?"],
  "R13-EF-067": ["modal_passive_be_participle","Applications receive checking; must + be + checked.","Under the new rules, every application must ___ by two reviewers before approval.","","be checked"],
  "R13-EF-068": ["reported_negative_command_infinitive","Tell + object + not to open reports the prohibition.","The instructor told us, 'Do not open the door.' Report the instruction: The instructor told us ___ the door.","","not to open"],
  "R13-EF-069": ["yet_negative_present_perfect","The expected arrival has not happened up to now; yet.","The parcel has not arrived ___. We are still waiting. Choose the usual word for an expected event that has not happened.","","yet"],
  "R13-EF-070": ["future_perfect_completion_deadline","By next June establishes the future deadline for completed interviews; will have completed.","By the end of next June, the team ___ all twelve scheduled interviews. Choose the future perfect form.","","will have completed"],
  "R13-EF-071": ["negative_phrase_modal_inversion","Fronted under no circumstances requires should before employees, then send.","Under no circumstances ___ confidential files to outsiders. Choose the formal inverted construction.","","should employees send"],
  "R13-EF-072": ["despite_noun_phrase_concession","Her lack of formal training is a noun phrase; despite introduces concession.","___ her lack of formal training, Leila completed the project successfully.","","Despite"],
  "R13-EF-073": ["zero_plural_sheep","Sheep has the same singular and plural form.","The farmer has one sheep and the neighbor has three ___.","","sheep"],
  "R13-EF-074": ["how_often_frequency_question","Twice a month is frequency, not duration; how often.","___ do the library volunteers meet? — Twice a month.","","How often"],
  "R13-EF-075": ["present_perfect_progressive_recent_activity","All morning and wet paint support recent ongoing activity; have been painting.","The paint is still wet. The workers are taking a short break after working on the wall all morning. Which sentence emphasizes the ongoing activity?","","They have been painting the wall."],
  "R13-EF-076": ["it_cleft_time_focus","It was + focused time at noon + that introduces the cleft.","Choose the grammatical it-cleft emphasizing the time: ___ the alarm stopped.","","It was at noon that"],
  "R13-EF-077": ["be_present_plural_agreement","They denotes two people and takes are.","Which sentence correctly introduces two people?","","They are my neighbors."],
  "R13-EF-078": ["indefinite_article_vowel_sound","Hour begins with a vowel sound because h is silent; use an.","A visitor waited for ___ hour outside the clinic.","","an"],
  "R13-EF-079": ["past_simple_did_negation_base_verb","Yesterday marks past time; did not takes base buy.","The shop was closed, so we ___ any bread yesterday.","","did not buy"],
  "R13-EF-080": ["comparative_adverb_early","Earlier is the comparative of early modifying arrived.","The second bus arrived ten minutes before the first. It arrived ___ than the first bus.","","earlier"],
  "R13-EF-081": ["gerund_after_preposition","In is a preposition and takes the gerund learning.","Nora is interested in ___ how solar panels work.","","learning"],
  "R13-EF-082": ["relative_adverb_place_where","The workshop is the location of assembly; where supplies the place relation.","This is the workshop ___ the robots are assembled.","","where"],
  "R13-EF-083": ["perfect_participle_prior_same_subject","The engineers completed checks before signing; having completed marks prior completion.","___ the safety checks before the launch, the engineers signed the report. Choose the perfect participle clause emphasizing prior completion.","","Having completed"],
  "R13-EF-084": ["however_adverb_concessive_clause","However carefully means no matter how carefully and introduces concession.","___ carefully the team plans, unexpected problems may still arise.","","However"],
  "R13-EF-085": ["any_negative_plural_quantity","A negative existential with plural pencils permits any.","There aren't ___ pencils in this box.","","any"],
  "R13-EF-086": ["explain_thing_to_recipient","Explain takes the thing explained and to before its recipient.","The librarian explained the new rule ___ the visitors.","","to"],
  "R13-EF-087": ["modal_prohibition","Entry is explicitly forbidden; mustn't expresses prohibition, not lack of necessity.","Entry is prohibited beyond this sign. You ___ enter the restricted area.","","mustn't"],
  "R13-EF-088": ["passive_perfect_infinitive_reporting","The destruction precedes the present belief and the archive receives the action; to have been destroyed.","The archive was destroyed in 1902, according to historians. It is believed ___ in a fire. Choose the passive perfect infinitive.","","to have been destroyed"],
  "R13-EF-089": ["possessive_pronoun_first_person_singular","Mine replaces my jacket without a following noun.","This jacket belongs to me. It is ___.","","mine"],
  "R13-EF-090": ["where_place_question","Next to the station answers a location question; where.","___ is the nearest pharmacy? — Next to the station.","","Where"],
  "R13-EF-091": ["plural_es_after_x","Box ends in x, so the plural is boxes.","There are two ___ of strawberries on the table.","","boxes"],
  "R13-EF-092": ["ordinal_third","Position three in a race uses ordinal third.","In a race, Lina finished in position number three. She finished ___.","","third"],
  "R13-EF-093": ["transport_preposition_by","By bus expresses the mode of transport without an article.","We travel to work ___ bus every morning.","","by"],
  "R13-EF-094": ["manner_adverb_ly","Clearly modifies explained, describing the manner of explanation.","The instructions were difficult, but Sam explained them ___.","","clearly"],
  "R13-EF-095": ["past_simple_irregular_find","Yesterday marks past time; the irregular past of find is found.","Yesterday the children ___ a small bird near the playground.","","found"],
  "R13-EF-096": ["a_few_plural_countable","Coins is plural countable; a few expresses a small number.","Only a ___ coins remained in the drawer.","","few"],
  "R13-EF-097": ["going_to_evidence_prediction","Dark clouds supply present evidence; be going to plus rain expresses the requested prediction.","Look at those dark clouds! Choose the conventional be going to prediction based on present evidence.","","It is going to rain."],
  "R13-EF-098": ["had_to_past_obligation","The rule applied yesterday; had to expresses past obligation.","The office rule required visitors to show ID yesterday. We ___ show ours.","","had to"],
  "R13-EF-099": ["stop_gerund_cease_activity","He ceased sending messages; stop texting, not stop to text.","During the meeting, Omar stopped ___ because his phone battery had died; he did not continue writing messages.","","texting"],
  "R13-EF-100": ["question_tag_present_simple_positive","Positive opens takes a negative does tag with it for library.","The new library opens at nine, ___?","","doesn't it"],
  "R13-EF-101": ["present_perfect_passive_plural","Both printers receive the completed action; have already been repaired.","The technician has already repaired both printers. Rewrite in the present perfect passive: Both printers ___.","","have already been repaired"],
  "R13-EF-102": ["adjective_enough_to_infinitive","Tall enough is followed by to reach to express sufficient ability.","The shelf is low, so the child is tall enough ___ the book without help.","","to reach"],
  "R13-EF-103": ["neither_of_two_negative","Neither charger worked means both of the two failed.","Two available chargers were tested, and neither worked. Choose the equivalent sentence.","","Neither charger worked."],
  "R13-EF-104": ["conditional_had_inversion","Remove if and invert had before the alarm; the past-perfect condition remains.","Choose the formal inverted equivalent of If the alarm had sounded earlier, we would have left sooner.","","Had the alarm sounded earlier, we would have left sooner."],
  "R13-EF-105": ["need_not_have_unnecessary_completed_action","Payment occurred but was unnecessary; needn't have paid explicitly expresses both.","The tickets were free, but I paid for them anyway. Choose the form explicitly expressing that I paid unnecessarily.","","I needn't have paid."],
  "R13-EF-106": ["relative_which_after_preposition","Under requires which referring to the procedure in this formal relative clause.","The committee adopted a procedure under ___ every application must be reviewed twice.","","which"],
  "R13-EF-107": ["what_fused_relative_subject","What the team needs most means the thing the team needs most.","___ the team needs most is reliable data.","","What"],
  "R13-EF-108": ["not_only_fronted_do_inversion","Fronted not only requires did before the subject and base lower.","Choose the formal inverted construction: Not only ___ the cost, but it also reduced waste.","","did the new process lower"],
  "R13-EF-109": ["plural_es_after_s","Bus ends in s; plural buses adds -es.","One bus is at the station. Two ___ are outside.","","buses"],
  "R13-EF-110": ["time_preposition_weekday","A named weekday takes on.","Our swimming lesson is ___ Tuesday.","","on"],
  "R13-EF-111": ["ed_adjective_experiencer","The students experience boredom; bored describes the experiencer.","The lecture was so uninteresting that the students lost interest. The students were ___.","","bored"],
  "R13-EF-112": ["stative_believe_simple_present","Believe describes a current opinion; simple present is the ordinary form.","Choose the ordinary present-tense form for a current opinion: I ___ that this plan is practical.","","believe"],
  "R13-EF-113": ["be_used_to_gerund","Be used to means accustomed to; prepositional to takes working.","After six months of night shifts, Ana is accustomed to working late. Ana is used to ___ late.","","working"],
  "R13-EF-114": ["remember_gerund_past_memory","The memory concerns a completed act; remember locking, not remember to lock.","I have a clear memory of locking the door before I left. I remember ___ the door.","","locking"],
  "R13-EF-115": ["would_rather_other_subject_past_form","Preference about another person's action uses the requested past form did not disclose.","I prefer you not to disclose these figures today. Choose the conventional past-form preference construction: I would rather you ___ these figures today.","","did not disclose"],
  "R13-EF-116": ["conditional_were_to_inversion","Remove if and place were before the supplier, retaining to withdraw.","Choose the formal inverted equivalent of If the supplier were to withdraw, we would need a backup plan.","","Were the supplier to withdraw, we would need a backup plan."],
  "R13-EF-117": ["regular_plural_possessive_apostrophe","Teachers is a regular plural ending in s; add only the apostrophe.","The bags belong to several teachers. They are the ___ bags.","","teachers'"],
  "R13-EF-118": ["modal_can_ability","Knowing how to swim establishes ability; can plus swim.","Mira knows how to swim. She ___ swim without help.","","can"],
  "R13-EF-119": ["how_many_plural_countable","Chairs are countable plural; how many asks their number.","___ chairs are in the classroom? — Twelve.","","How many"],
  "R13-EF-120": ["affirmative_imperative_base_verb","A direct positive command uses the base verb write.","Choose the direct instruction on a classroom sign: ___ your name here.","","Write"],
  "R13-EF-121": ["plural_noun_substitution_ones","Ones replaces plural shoes after red.","I prefer the blue shoes to the red ___.","","ones"],
  "R13-EF-122": ["ago_finished_past_interval","Three years ago locates the opening before now.","The library opened three years ___.","","ago"],
  "R13-EF-123": ["so_auxiliary_agreement_present_simple","Enjoy is a present-simple lexical verb; so do I expresses positive agreement.","I enjoy puzzles. — So ___ I.","","do"],
  "R13-EF-124": ["whose_possession_question","Belongs to Dana answers a possession question; whose modifies umbrella.","___ umbrella is this? — It belongs to Dana.","","Whose"],
  "R13-EF-125": ["embedded_wh_question_statement_order","The embedded where clause takes subject before verb: the station is.","Could you tell me where ___?","","the station is"],
  "R13-EF-126": ["future_progressive_at_time","The requested form denotes an action in progress at 10 tomorrow; will be taking.","Choose the form emphasizing an action in progress at 10 tomorrow: I ___ an exam then.","","will be taking"],
  "R13-EF-127": ["purpose_so_that_finite_clause","Understanding is the intended result of speaking slowly; so that introduces purpose.","She spoke slowly ___ the visitors could understand every instruction.","","so that"],
  "R13-EF-128": ["past_perfect_progressive_duration","Two hours of waiting preceded the past arrival; had been waiting.","Choose the form emphasizing duration before a past event: They ___ for two hours when the rescue team arrived.","","had been waiting"],
  "R13-EF-129": ["no_sooner_past_perfect_inversion","Fronted no sooner requires had before the subject, followed by made and than.","Choose the formal past-perfect inversion: No sooner ___ the announcement than the phones began ringing.","","had the manager made"],
  "R13-EF-130": ["wish_present_counterfactual_state","Not knowing now is contrary to the desired present state; wish I knew.","I do not know the answer now. I wish I ___ it.","","knew"],
  "R13-EF-131": ["modal_perfect_negative_deduction","Only one door rules out another entrance; cannot have entered expresses impossibility.","The room has only one door. Choose the strongest negative deduction about the past: The visitor ___ entered through another door.","","cannot have"],
  "R13-EF-132": ["correlative_comparative_the_the","The clearer ... the fewer expresses linked changes in clarity and errors.","Choose the grammatical paired comparative: ___ the instructions are, the fewer errors learners make.","","The clearer"],
  "R13-EF-001": ["indefinite_article_vowel_sound","Elephant begins with a vowel sound; an marks one unspecified countable animal.","We saw ___ elephant at the zoo.","","an"],
  "R13-EF-002": ["definite_article_anaphoric_reference","The second mention identifies the notebook already introduced.","Mira bought a notebook. ___ notebook has a blue cover.","","The"],
  "R13-EF-003": ["subject_pronoun_masculine_singular","The blank is the subject of lives and refers to uncle, so he.","This is my uncle. ___ lives in Astana.","","He"],
  "R13-EF-004": ["possessive_determiner_first_person_plural","Our modifies classroom; ours replaces a noun phrase.","We have a new classroom. ___ classroom is large.","","Our"],
  "R13-EF-005": ["be_present_plural_agreement","Two windows is plural, requiring are.","The two windows ___ open.","","are"],
  "R13-EF-006": ["be_question_singular_inversion","Singular your bag requires is before the subject.","___ your bag under the desk?","","Is"],
  "R13-EF-007": ["present_simple_third_person_singular","Museum is singular; every day marks a routine; open takes -s.","The museum ___ at nine every day.","","opens"],
  "R13-EF-008": ["present_simple_plural_do_negation","Plural cousins takes do not plus bare eat.","My cousins ___ eat meat.","","don't"],
  "R13-EF-009": ["present_simple_singular_do_question","Singular train requires does before the subject and bare leave.","What time ___ the train leave on Mondays?","","does"],
  "R13-EF-010": ["object_pronoun_third_person_plural","Help takes an object; those students is replaced by them.","I know those students. I often help ___.","","them"],
  "R13-EF-011": ["present_progressive_current_action","Look signals an ongoing action; singular cat takes is climbing.","Look! The cat ___ up the tree.","","is climbing"],
  "R13-EF-012": ["past_simple_finished_time","Last Saturday establishes finished past time; visit takes -ed.","Last Saturday we ___ a science exhibition.","","visited"],
  "R13-EF-013": ["past_progressive_interrupted_action","Cooking was underway when the lights went out.","At 8 p.m. yesterday, I ___ dinner when the lights went out.","","was cooking"],
  "R13-EF-014": ["will_spontaneous_decision","A decision at the moment of speaking takes will plus answer.","The phone is ringing. I have just decided to answer it. I ___ it.","","will answer"],
  "R13-EF-015": ["modal_prohibition","Explicit prohibition requires must not, not absence of obligation.","The safety notice explicitly forbids touching the exposed wire. You ___ touch it.","","mustn't"],
  "R13-EF-016": ["modal_absence_of_obligation","A free ticket removes the need to pay; do not have to.","The ticket is free, so you ___ pay.","","don't have to"],
  "R13-EF-017": ["comparative_short_adjective","Short takes -er before than.","This route is ___ than the old one.","","shorter"],
  "R13-EF-018": ["superlative_group_comparison","Of all five establishes a group comparison; use the fastest.","Of all five runners, Dana is ___.","","the fastest"],
  "R13-EF-019": ["time_preposition_clock_point","10:30 is a clock time, taking at.","The workshop starts ___ 10:30.","","at"],
  "R13-EF-020": ["duration_preposition_for","Three days denotes duration rather than starting point; use for.","We stayed in the village ___ three days.","","for"],
  "R13-EF-021": ["present_perfect_current_result","Lost keys have a present consequence; have lost is the valid option.","I ___ my keys, so I cannot unlock the door now.","","have lost"],
  "R13-EF-022": ["since_continuing_start_point","2021 is the starting point of an ongoing situation, requiring since.","She has lived here ___ 2021.","","since"],
  "R13-EF-023": ["past_perfect_prior_event","The film started before the past arrival; had already started.","By the time we arrived, the film ___ already started.","","had"],
  "R13-EF-024": ["first_conditional_future_result","Present improves sets a realistic future condition; will go is the result.","If the weather improves tomorrow, we ___ hiking.","","will go"],
  "R13-EF-025": ["second_conditional_hypothetical_result","Had more time is hypothetical now; would learn is its result.","If I had more free time, I ___ another language.","","would learn"],
  "R13-EF-026": ["present_passive_plural_agreement","Plural certificates receive the action routinely; are plus issued.","These certificates ___ by the office every month.","","are issued"],
  "R13-EF-027": ["past_passive_singular_agreement","Singular bridge receives the action at a past date; was plus built.","The bridge ___ in 1998.","","was built"],
  "R13-EF-028": ["reported_be_standard_backshift","Under explicitly requested backshift, am changes to was for he.","Yesterday Leo said, 'I am tired.' Report his words using standard backshift: Leo said he ___ tired.","","was"],
  "R13-EF-029": ["gerund_after_avoid","Avoid selects an -ing complement, so driving.","She avoids ___ late at night.","","driving"],
  "R13-EF-030": ["to_infinitive_after_decide","Decide selects a to-infinitive, so to start.","They decided ___ the project next week.","","to start"],
  "R13-EF-031": ["relative_possessive_determiner","The article belongs to the researcher; whose modifies article.","The researcher ___ article won the prize thanked her team.","","whose"],
  "R13-EF-032": ["nonrestrictive_relative_thing_subject","Commas mark a nonrestrictive clause; which refers to laboratory as subject.","The laboratory, ___ opened in 2015, now employs 40 people.","","which"],
  "R13-EF-033": ["concessive_subordinator_finite_clause","The forecast was unfavorable is finite; although introduces concession.","___ the forecast was unfavorable, the expedition continued.","","Although"],
  "R13-EF-034": ["contrast_transition_counterexpectation","Flaws contradict promising results; nevertheless marks contrast.","The initial results were promising. ___, further tests revealed several flaws.","","Nevertheless"],
  "R13-EF-035": ["third_conditional_counterfactual_past_result","Had checked is counterfactual past; would have found is its unreal consequence.","If we had checked the figures, we ___ the error before publication.","","would have found"],
  "R13-EF-036": ["modal_perfect_past_deduction","Context supplies strong evidence of a past action; must have spilled.","The floor is wet, although it was dry when I left. Someone ___ spilled water while I was away; I cannot think of any other explanation.","","must have"],
  "R13-EF-037": ["restrictive_only_after_inversion","Fronted only after triggers did + subject + bare discover.","Only after the final test ___ the cause of the failure.","","did the engineers discover"],
  "R13-EF-038": ["perfect_participle_prior_same_subject","Nina read before assembling; having read marks the earlier action by the same subject.","___ the instructions carefully, Nina assembled the device without difficulty.","","Having read"],
  "R13-EF-039": ["parallel_coordinated_infinitives","Analyze and formulate share to; draw matches their base form.","The course teaches students to analyze data, formulate hypotheses, and ___ conclusions.","","draw"],
  "R13-EF-040": ["mandative_subjunctive_passive","Formal American English recommend that takes base be plus revised.","In formal American English, the committee recommended that the proposal ___ revised before the vote.","","be"],
  "R13-FM-001": [
    "add_unlike_denominators",
    "3/4=6/8; 6/8+1/8=7/8",
    "3/4 + 1/8",
    "",
    "7/8"
  ],
  "R13-FM-002": [
    "subtract_unlike_denominators",
    "10/12−3/12=7/12",
    "5/6 − 1/4",
    "",
    "7/12"
  ],
  "R13-FM-003": [
    "multiply_fractions",
    "(2×9)/(3×10)=3/5",
    "2/3 · 9/10",
    "",
    "3/5"
  ],
  "R13-FM-004": [
    "divide_fractions",
    "(3/5)×(10/9)=2/3",
    "3/5 ÷ 9/10",
    "",
    "2/3"
  ],
  "R13-FM-005": [
    "fraction_of_quantity",
    "24×5/8=15",
    "5/8 of 24",
    "",
    "15"
  ],
  "R13-FM-006": [
    "add_decimals",
    "4.80+0.75=5.55",
    "4.8 + 0.75",
    "",
    "5.55"
  ],
  "R13-FM-007": [
    "multiply_decimals",
    "24×35/1000=0.84",
    "2.4 · 0.35",
    "",
    "0.84"
  ],
  "R13-FM-008": [
    "divide_decimals",
    "72/6=12",
    "7.2 ÷ 0.6",
    "",
    "12"
  ],
  "R13-FM-009": [
    "add_subtract_signed_integers",
    "−7+12−9=−4",
    "−7 + 12 − 9",
    "",
    "−4"
  ],
  "R13-FM-010": [
    "multiply_signed_integers",
    "−4×(−5)=20",
    "−4(3 − 8)",
    "",
    "20"
  ],
  "R13-FM-011": [
    "parentheses_before_multiplication",
    "18−2×7=4",
    "18 − 2(3 + 4)",
    "",
    "4"
  ],
  "R13-FM-012": [
    "greatest_common_divisor",
    "gcd(18,24)=6",
    "Greatest common divisor of 18 and 24",
    "",
    "6"
  ],
  "R13-FM-013": [
    "least_common_multiple",
    "lcm(6,14)=42",
    "Least common multiple of 6 and 14",
    "",
    "42"
  ],
  "R13-FM-014": [
    "reduce_ratio",
    "28:42=2:3",
    "Simplify the ratio 28:42",
    "",
    "2:3"
  ],
  "R13-FM-015": [
    "partition_by_ratio",
    "45×2/5=18",
    "45 balls are split in a 2:3 ratio. How many are in the smaller group?",
    "",
    "18"
  ],
  "R13-FM-016": [
    "unit_price_scale",
    "900/3×7=2100",
    "3 notebooks cost 900 tenge. What do 7 cost at the same unit price?",
    "",
    "2100"
  ],
  "R13-FM-017": [
    "average_speed",
    "30/2.5=12",
    "A cyclist travels 30 km in 2.5 hours. Average speed in km/h?",
    "",
    "12"
  ],
  "R13-FM-018": [
    "percent_of_quantity",
    "240×0.15=36",
    "Find 15% of 240",
    "",
    "36"
  ],
  "R13-FM-019": [
    "discount_final_price",
    "8000×0.75=6000",
    "An 8000-tenge item is discounted by 25%. New price?",
    "",
    "6000"
  ],
  "R13-FM-020": [
    "percent_change",
    "(650−500)/500=30%",
    "A price rises from 500 to 650. By what percent?",
    "",
    "30%"
  ],
  "R13-FM-021": [
    "reverse_discount",
    "4800/0.8=6000",
    "After a 20% discount, the price is 4800 tenge. Original price?",
    "",
    "6000"
  ],
  "R13-FM-022": [
    "one_step_linear_equation",
    "31−13=18",
    "x + 13 = 31",
    "",
    "18"
  ],
  "R13-FM-023": [
    "two_step_linear_equation",
    "(28+7)/5=7",
    "5x − 7 = 28",
    "",
    "7"
  ],
  "R13-FM-024": [
    "linear_equation_parentheses",
    "27/3−4=5",
    "3(x + 4) = 27",
    "",
    "5"
  ],
  "R13-FM-025": [
    "linear_equation_both_sides",
    "3x=18",
    "7x + 2 = 4x + 20",
    "",
    "6"
  ],
  "R13-FM-026": [
    "combine_like_terms",
    "(4−2)a+3+5=2a+8",
    "Simplify 4a + 3 − 2a + 5",
    "",
    "2a+8"
  ],
  "R13-FM-027": [
    "evaluate_signed_substitution",
    "3×4+2=14",
    "Evaluate 3a²−a when a=−2",
    "",
    "14"
  ],
  "R13-FM-028": [
    "rectangle_width_from_perimeter",
    "34/2−11=6",
    "A rectangle has perimeter 34 cm and length 11 cm. Width?",
    "",
    "6 cm"
  ],
  "R13-FM-029": [
    "triangle_area",
    "12×7/2=42",
    "A triangle has base 12 cm and perpendicular height 7 cm. Area?",
    "",
    "42 cm²"
  ],
  "R13-FM-030": [
    "triangle_angle_sum",
    "180−48−67=65",
    "Two triangle angles are 48° and 67°. Find the third.",
    "",
    "65°"
  ],
  "R13-FM-031": [
    "cube_volume",
    "4³=64",
    "Volume of a cube with edge 4 cm?",
    "",
    "64 cm³"
  ],
  "R13-FM-032": [
    "composite_area_difference",
    "8×6−2×3=42",
    "A 2×3 cm rectangle is cut out of an 8×6 cm rectangle. Remaining area?",
    "",
    "42 cm²"
  ],
  "R13-FM-033": [
    "coordinate_quadrant",
    "negative x, positive y → II",
    "In which quadrant is (−3, 4)?",
    "",
    "II"
  ],
  "R13-FM-034": [
    "horizontal_coordinate_distance",
    "|5−(−2)|=7",
    "Distance between (−2, 3) and (5, 3)",
    "",
    "7"
  ],
  "R13-FM-035": [
    "arithmetic_sequence_next",
    "common difference 5 → 24",
    "Find the next term of the arithmetic sequence 4, 9, 14, 19, …",
    "",
    "24"
  ],
  "R13-FM-036": [
    "linear_function_table",
    "2×0+3=3; 2×1+3=5; 2×2+3=7",
    "Find y for x=0, 1, 2 given y=2x+3. Enter three values in order, separated by commas.",
    "",
    "3,5,7"
  ],
  "R13-FM-037": [
    "arithmetic_mean",
    "40/5=8",
    "Mean of 4, 7, 7, 10, 12",
    "",
    "8"
  ],
  "R13-FM-038": [
    "median_even_count",
    "(5+9)/2=7",
    "Median of 3, 9, 5, 12",
    "",
    "7"
  ],
  "R13-FM-039": [
    "simple_probability",
    "3/(3+7)=3/10",
    "A bag contains 3 blue and 7 red balls. Probability of drawing a blue ball uniformly at random?",
    "",
    "3/10"
  ],
  "R13-FM-040": [
    "evaluate_roots_and_powers",
    "9+8=17",
    "√81 + 2³",
    "",
    "17"
  ],
  "R13-SM-001": [
    "linear_equation_parentheses_both_sides",
    "10x−15=3x+27 → x=6",
    "Solve the equation.",
    "5(2x−3)=3(x+9)",
    "6"
  ],
  "R13-SM-002": [
    "linear_equation_fractional_coefficients",
    "2(x−2)+3(x+1)=54 → 5x=55",
    "Solve the equation.",
    "(x−2)/3+(x+1)/2=9",
    "11"
  ],
  "R13-SM-003": [
    "linear_equation_parentheses_both_sides",
    "10−6x=4x → x=1",
    "Solve the equation.",
    "7−3(2x−1)=4x",
    "1"
  ],
  "R13-SM-004": [
    "linear_equation_decimal_coefficients",
    "4.2=0.3x → x=14",
    "Solve the equation.",
    "0.4x+1.2=0.7x−3",
    "14"
  ],
  "R13-SM-005": [
    "linear_equation_fractional_coefficients",
    "3x+5=2x−2 → x=−7",
    "Solve the equation.",
    "(3x+5)/4=(x−1)/2",
    "-7"
  ],
  "R13-SM-006": [
    "slope_from_two_points",
    "(−5−7)/(4−(−2))=−2",
    "Find the slope through the two points.",
    "(−2,7), (4,−5)",
    "-2"
  ],
  "R13-SM-007": [
    "slope_from_two_points",
    "(5−(−4))/(9−3)=3/2",
    "Find the slope through the two points.",
    "(3,−4), (9,5)",
    "3/2"
  ],
  "R13-SM-008": [
    "intercept_from_point_and_slope",
    "b=−2−12=−14",
    "The line passes through the stated point. Find b.",
    "y=3x+b; (4,−2)",
    "-14"
  ],
  "R13-SM-009": [
    "intercept_from_point_and_slope",
    "b=8−6=2",
    "The line passes through the stated point. Find b.",
    "y=−2x+b; (−3,8)",
    "2"
  ],
  "R13-SM-010": [
    "parallel_line_slope",
    "y=−2x/5+2",
    "Find the slope of a parallel line.",
    "2x+5y=10",
    "-2/5"
  ],
  "R13-SM-011": [
    "perpendicular_line_slope",
    "−1/(−4)=1/4",
    "Find the slope of a perpendicular line.",
    "y=−4x+9",
    "1/4"
  ],
  "R13-SM-012": [
    "system_elimination",
    "3x=15",
    "Find x in the system.",
    "2x+y=13; x−y=2",
    "5"
  ],
  "R13-SM-013": [
    "system_elimination",
    "2x=8; y=2",
    "Find y in the system.",
    "3x+2y=16; x+2y=8",
    "2"
  ],
  "R13-SM-014": [
    "system_inconsistent_parameter",
    "second left side=2×first when k=6; 20≠18",
    "For what k does the system have no solution?",
    "2x+3y=9; 4x+ky=20",
    "6"
  ],
  "R13-SM-015": [
    "linear_inequality_negative_divisor",
    "−3x>12 → x<−4",
    "Solve the inequality.",
    "−3x+7>19",
    "x<−4"
  ],
  "R13-SM-016": [
    "compound_inequality_integer_count",
    "1≤x<5 → four integers",
    "How many integers x satisfy the inequality?",
    "2≤3x−1<14",
    "4"
  ],
  "R13-SM-017": [
    "linear_inequality_integer_maximum",
    "n≤95/12; greatest integer 7",
    "Find the greatest nonnegative integer n.",
    "45+12n≤140",
    "7"
  ],
  "R13-SM-018": [
    "linear_intersection_common_output",
    "3x=15; f(5)=7",
    "Find the common output at intersection.",
    "f(x)=2x−3; g(x)=−x+12",
    "7"
  ],
  "R13-SM-019": [
    "linear_coefficient_from_point",
    "4a=−12",
    "Find a.",
    "f(x)=ax+5; f(4)=−7",
    "-3"
  ],
  "R13-SM-020": [
    "intercept_from_two_points",
    "slope 3; f(0)=9−6",
    "For linear f, find f(0).",
    "f(2)=9; f(7)=24",
    "3"
  ],
  "R13-SM-021": [
    "identity_parameter",
    "−4a=12",
    "For what a does the equation have infinitely many solutions?",
    "4(x−a)=4x+12",
    "-3"
  ],
  "R13-SM-022": [
    "quadratic_factor_roots",
    "(x−3)(x−4)=0; larger 4",
    "Find the larger root.",
    "x²−7x+12=0",
    "4"
  ],
  "R13-SM-023": [
    "discriminant_parameter_no_real_roots",
    "36−4k<0 → k>9",
    "What condition on k gives no real roots?",
    "x²+6x+k=0",
    "k>9"
  ],
  "R13-SM-024": [
    "quadratic_extremum_vertex_form",
    "squared term ≥0; min −8",
    "Find the minimum.",
    "y=2(x−3)²−8",
    "-8"
  ],
  "R13-SM-025": [
    "quadratic_extremum_standard_form",
    "x=5; y=−25+50−16=9",
    "Find the maximum.",
    "y=−x²+10x−16",
    "9"
  ],
  "R13-SM-026": [
    "quadratic_factor_roots_nonnegative",
    "−5(t−5)(t+1)=0; t≥0 gives 5",
    "Find the nonnegative root.",
    "−5t²+20t+25=0",
    "5"
  ],
  "R13-SM-027": [
    "expand_binomials_coefficient",
    "x²−2x−24; coefficient −2",
    "Find the coefficient of x.",
    "(x+4)(x−6)",
    "-2"
  ],
  "R13-SM-028": [
    "polynomial_factor_parameter",
    "8−8+2a−6=0 → a=3",
    "Find a.",
    "P(x)=x³−2x²+ax−6; P(2)=0",
    "3"
  ],
  "R13-SM-029": [
    "cancel_rational_factor_domain",
    "(x−4)(x+4)/(x−4), x≠4",
    "Simplify the expression.",
    "(x²−16)/(x−4), x≠4",
    "x+4"
  ],
  "R13-SM-030": [
    "exponent_laws_quotient",
    "4x⁶y⁴/(4xy)=x⁵y³",
    "Simplify the expression.",
    "(2x³y²)²/(4xy), xy≠0",
    "x^5y^3"
  ],
  "R13-SM-031": [
    "exponential_growth_rate_from_base",
    "1.15−1=0.15",
    "Find the percent growth per unit of t.",
    "200·1.15^t",
    "15%"
  ],
  "R13-SM-032": [
    "exponential_equation_common_base",
    "(1/2)^(t/3)=1/8 → t/3=3",
    "Find t.",
    "800·(1/2)^(t/3)=100",
    "9"
  ],
  "R13-SM-033": [
    "exponential_base_from_values",
    "a=6; b²=9; b>0",
    "Find b.",
    "f(x)=ab^x; f(0)=6; f(2)=54; b>0",
    "3"
  ],
  "R13-SM-034": [
    "rational_equation_domain",
    "6=x−1",
    "Solve the equation.",
    "3/(x−1)=1/2",
    "7"
  ],
  "R13-SM-035": [
    "rational_equation_domain",
    "x+2=2x−6 → x=8≠3",
    "Solve the equation.",
    "(x+2)/(x−3)=2",
    "8"
  ],
  "R13-SM-036": [
    "radical_equation_single_square",
    "2x+1=49",
    "Find the real solution.",
    "√(2x+1)=7",
    "24"
  ],
  "R13-SM-037": [
    "radical_equation_extraneous_check",
    "x²−x−6=0; x≥0 → 3",
    "Find the real solution.",
    "√(x+6)=x",
    "3"
  ],
  "R13-SM-038": [
    "absolute_value_equation_two_branches",
    "2x−5=±9 → −2,7",
    "Find the smaller root.",
    "|2x−5|=9",
    "-2"
  ],
  "R13-SM-039": [
    "absolute_value_inequality_integer_count",
    "1≤x≤7 → 7 integers",
    "How many integers x satisfy the inequality?",
    "|x−4|≤3",
    "7"
  ],
  "R13-SM-040": [
    "line_parabola_intersection_root_sum",
    "x²−3x−4=0; roots sum 3",
    "Find the sum of x-coordinates of solutions.",
    "y=x²; y=3x+4",
    "3"
  ],
  "R13-SM-041": [
    "line_parabola_tangency_count",
    "x²−6x+9=0 → one intersection",
    "How many intersection points do the graphs have?",
    "y=x²+2; y=6x−7",
    "1"
  ],
  "R13-SM-042": [
    "quadratic_parameter_given_root",
    "49−7(a+2)+2a=0 → a=7",
    "Find a given the stated root.",
    "x²−(a+2)x+2a=0; x=7",
    "7"
  ],
  "R13-SM-043": [
    "average_speed_unit_conversion",
    "3.6/(12/60)=18",
    "A traveler covers 3.6 km in 12 minutes. Find average speed in km/h.",
    "3.6 km / 12 min",
    "18"
  ],
  "R13-SM-044": [
    "successive_percent_change",
    "(100−96)/100=4%",
    "A price changes from 100 to 120 to 96. By what percent is the final price below the original?",
    "100 → 120 → 96",
    "4%"
  ],
  "R13-SM-045": [
    "missing_value_from_mean",
    "5×18−67=23",
    "Five numbers have mean 18; four sum to 67. Find the fifth.",
    "mean=18; n=5; sum of first 4=67",
    "23"
  ],
  "R13-SM-046": [
    "range_translation_invariance",
    "(max+5)−(min+5)=max−min",
    "Five is added to each value. By how much does the range change?",
    "2,4,6,8,10 → 7,9,11,13,15",
    "0"
  ],
  "R13-SM-047": [
    "residual_observed_minus_predicted",
    "25−(18+4)=3",
    "Find the residual: observed minus predicted.",
    "ŷ=1.8x+4; x=10; y=25",
    "3"
  ],
  "R13-SM-048": [
    "conditional_probability",
    "(9/60)/(24/60)=3/8",
    "Find conditional probability P(B|A).",
    "P(A)=24/60; P(A∩B)=9/60",
    "3/8"
  ],
  "R13-SM-049": [
    "sample_proportion_extrapolation",
    "1200×70/200=420",
    "In a random sample 70 of 200 support a proposal. Estimate supporters in a population of 1200.",
    "70/200; N=1200",
    "420"
  ],
  "R13-SM-050": [
    "margin_of_error_endpoint",
    "48+3=51%",
    "Estimate 48% with margin ±3 percentage points. Find the upper endpoint.",
    "48% ± 3 percentage points",
    "51%"
  ],
  "R13-SM-051": [
    "weighted_mean",
    "(12×15+8×25)/20=19",
    "Two groups have 12 values with mean 15 and 8 values with mean 25. Find the combined mean.",
    "n₁=12, mean₁=15; n₂=8, mean₂=25",
    "19"
  ],
  "R13-SM-052": [
    "triangle_angles_ratio",
    "180×4/9=80",
    "Triangle angles are in ratio 2:3:4. Find the largest.",
    "2:3:4",
    "80°"
  ],
  "R13-SM-053": [
    "side_ratio_from_area_ratio",
    "√16:√81=4:9",
    "Similar figures have area ratio 16:81. Find the corresponding side ratio.",
    "area ratio 16:81",
    "4:9"
  ],
  "R13-SM-054": [
    "pythagorean_missing_leg",
    "√(289−64)=15",
    "A right triangle has hypotenuse 17 and leg 8. Find the other leg.",
    "c=17; a=8",
    "15"
  ],
  "R13-SM-055": [
    "sine_ratio",
    "opposite/hypotenuse=5/13",
    "In a right triangle, the leg opposite θ is 5 and the hypotenuse is 13. Find sin θ.",
    "opposite=5; hypotenuse=13",
    "5/13"
  ],
  "R13-SM-056": [
    "sector_area_degrees",
    "120/360×36π=12π",
    "Find sector area with radius 6 and central angle 120°.",
    "r=6; θ=120°",
    "12π"
  ],
  "R13-SM-057": [
    "circle_radius_from_equation",
    "√49=7",
    "Find the circle radius.",
    "(x−3)²+(y+2)²=49",
    "7"
  ],
  "R13-SM-058": [
    "cylinder_volume",
    "π×9×10=90π",
    "Find volume of a cylinder with radius 3 and height 10.",
    "r=3; h=10",
    "90π"
  ],
  "R13-SM-059": [
    "volume_scale_factor",
    "1.5³=27/8",
    "A cube edge is multiplied by 1.5. Find the ratio of new volume to original volume.",
    "edge factor=1.5",
    "27/8"
  ],
  "R13-SM-060": [
    "degrees_to_radians",
    "150π/180=5π/6",
    "Convert the angle from degrees to radians.",
    "150°",
    "5π/6"
  ]
}
METRICS = ("extra", "hints", "mnemonic", "recall", "transfer")


def raw_id(bank, skill):
    # Stable, collision-resistant ID for this source group. Not a mastery ID.
    payload = json.dumps([bank, skill], ensure_ascii=False, separators=(",", ":"))
    return "raw." + hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


def topic_candidate(bank, skill):
    if bank == "ef":
        return ENGLISH_FOUNDATION_TOPICS.get(skill)
    if bank in ENGLISH_DIAGNOSTIC_TOPICS and skill in ENGLISH_DIAGNOSTIC_TOPICS[bank]:
        return ENGLISH_DIAGNOSTIC_TOPICS[bank][skill]
    if bank == "cs":
        return CS_TOPICS.get(skill)
    if bank in MIXED_TIMED_TOPICS:
        return MIXED_TIMED_TOPICS[bank].get(skill)
    if bank == "fm" and skill in FOUNDATION_TOPICS:
        return "math.foundation." + skill
    if bank == "sm":
        return SAT_MATH_TOPICS.get(skill)
    if bank in ("dm", "pi"):
        match = re.fullmatch(r"(ALG|ADV|PSD|GEO)-(\d{2})", skill)
        if match:
            domain, number = match.group(1), int(match.group(2))
            if 1 <= number <= len(MATH_TOPICS[domain]):
                return "math." + domain.lower() + "." + MATH_TOPICS[domain][number - 1]
    if bank in DRILL_DOMAINS:
        domain = DRILL_DOMAINS[bank]
        if skill in MATH_TOPICS[domain]:
            return "math." + domain.lower() + "." + skill
    if bank == "rw" and skill in RW_ALIAS:
        return "english.sat_rw." + RW_ALIAS[skill]
    return None


# R3B.3: coverage is a structural audit, not pedagogical acceptance.
GUIDED_ROLES = frozenset(("guided_learning", "mixed_learning"))
TEACHING_DIMENSIONS = ("theory", "workedExample", "progressiveHints", "errorClinic",
                       "memoryAnchor", "activeRecall", "transfer", "answerCheck")


def teaching_flags(question):
    p = question.get("pedagogy") or {}
    steps = p.get("steps") or []
    hints = p.get("progressive_hints") or []
    transfer = p.get("transfer") or {}
    return {
        "theory": localized(p.get("concept")),
        "workedExample": isinstance(steps, list) and len(steps) >= 2 and all(localized(x) for x in steps),
        "progressiveHints": isinstance(hints, list) and len(hints) == 3 and all(localized(x) for x in hints),
        "errorClinic": localized(p.get("trap")),
        "memoryAnchor": localized(p.get("mnemonic")),
        "activeRecall": localized(p.get("recall_prompt")),
        "transfer": bool(localized(transfer.get("prompt")) and localized(transfer.get("solution"))
                         and str(transfer.get("answer", "")).strip()),
        "answerCheck": localized(p.get("check")),
    }


def knowledge_coverage_matrix(micro_rows, micro_evidence, flags, roles, fingerprints):
    """Conserve every question; separate guided content, practice capacity and acceptance."""
    from collections import Counter, defaultdict
    all_ids = [qid for ids in micro_rows.values() for qid in ids]
    if len(all_ids) != len(set(all_ids)) or set(all_ids) != set(micro_evidence) or set(all_ids) != set(flags):
        raise ValueError("Knowledge coverage matrix must conserve every reviewed source question")
    objective_index = defaultdict(set)
    topic_index = defaultdict(set)
    exact_index = defaultdict(set)
    rows = []
    absent = Counter()
    for mid, ids in sorted(micro_rows.items()):
        ids = sorted(ids)
        guided = [qid for qid in ids if roles[qid] in GUIDED_ROLES]
        by_role = {}
        for role in sorted({roles[qid] for qid in ids}):
            members = [qid for qid in ids if roles[qid] == role]
            by_role[role] = {"questionIds": members, "items": len(members),
                             "distinctExactTasks": len({fingerprints[qid] for qid in members})}
        dimensions = {}
        for metric in TEACHING_DIMENSIONS:
            present = [qid for qid in guided if flags[qid][metric]]
            missing = [qid for qid in guided if not flags[qid][metric]]
            dimensions[metric] = {"presentGuidedQuestionIds": present,
                                  "missingGuidedQuestionIds": missing,
                                  "status": "NO_GUIDED_ITEM" if not guided else
                                            "ABSENT" if not present else "PARTIAL" if missing else "PRESENT"}
            if not present:
                absent[metric] += 1
        objectives = {micro_evidence[qid]["objective"] for qid in ids}
        topics = {micro_evidence[qid]["topicId"] for qid in ids}
        if len(objectives) != 1 or len(topics) != 1:
            raise ValueError("Candidate micro-skill identity collision: " + mid)
        objective = next(iter(objectives))
        topic = next(iter(topics))
        objective_index[objective].add(mid)
        topic_index[topic].add(mid)
        for qid in ids:
            exact_index[fingerprints[qid]].add(mid)
        guided_distinct = len({fingerprints[qid] for qid in guided})
        rows.append({"candidateMicroSkillId": mid, "candidateTopicId": topic,
                     "objective": objective, "questionIds": ids,
                     "roleInventory": by_role, "guidedDistinctExactTasks": guided_distinct,
                     "guidedPracticeTarget": 3, "missingGuidedDistinctTasks": max(0, 3 - guided_distinct),
                     "teachingDimensions": dimensions,
                     "independentAssessment": {"status": "NOT_QUALIFIED", "acceptedTaskIds": []},
                     "delayedRetest": {"status": "NOT_QUALIFIED"},
                     "semanticQualification": "PENDING_INDEPENDENT_REVIEW"})
    same_label = [{"objective": obj, "candidateMicroSkillIds": sorted(mids),
                   "decision": "PENDING_EQUIVALENCE_REVIEW"}
                  for obj, mids in sorted(objective_index.items()) if len(mids) > 1]
    duplicate_conflicts = sorted({tuple(sorted(mids)) for mids in exact_index.values() if len(mids) > 1})
    return {
        "schemaVersion": "canonical-knowledge-coverage-candidate-v1",
        "status": "STRUCTURAL_AUDIT_ONLY",
        "policy": {"guidedRoles": sorted(GUIDED_ROLES),
                   "practiceTargetIsPlanningHeuristic": True,
                   "memoryAnchorIsNotVisualDiagram": True,
                   "structuralLocalizationIsNotSemanticAcceptance": True,
                   "diagnosticAndTimedItemsAreNotIndependentAssessment": True,
                   "noAutomaticSemanticMerge": True},
        "summary": {"auditedQuestions": len(all_ids), "auditedCandidates": len(rows),
                    "candidatesWithoutGuidedItems": sum(not r["guidedDistinctExactTasks"] for r in rows),
                    "candidatesBelowGuidedPracticeTarget": sum(bool(r["missingGuidedDistinctTasks"]) for r in rows),
                    "missingGuidedDistinctTasksBeforeNormalization": sum(r["missingGuidedDistinctTasks"] for r in rows),
                    "candidatesWithoutGuidedDimension": {m: absent[m] for m in TEACHING_DIMENSIONS},
                    "sameObjectiveCrossCandidateReviewGroups": len(same_label),
                    "exactTaskCrossCandidateReviewGroups": len(duplicate_conflicts),
                    "independentlyQualifiedCandidates": 0},
        "rows": rows,
        "normalizationReview": {"sameObjectiveAcrossCandidates": same_label,
                                "exactTaskCrossCandidateConflicts": [
                                    {"candidateMicroSkillIds": list(mids), "decision": "PENDING_EQUIVALENCE_REVIEW"}
                                    for mids in duplicate_conflicts],
                                "topicReviewGroups": [
                                    {"candidateTopicId": topic, "candidateMicroSkillIds": sorted(mids),
                                     "decision": "PENDING_GRANULARITY_REVIEW"}
                                    for topic, mids in sorted(topic_index.items())]},
    }


# R3B.4: explicit author-reviewed proposals, never runtime or independent acceptance.
# Membership snapshots prevent accidental expansion when candidate topics or objectives change.
NORMALIZATION_AUTHOR_GROUPS = [
    ["math.geo.circles.circle_area_radius","circle_area_radius",["D1-GEO-02-Q3","PV2-TIMED-1-18","PV2-DR-GEO-area_volume-1-05","PV2-DR-GEO-circles-1-03"],"Compute circle area from given radius using pi times radius squared; reporting a coefficient versus full expression does not change the core operation."],
    ["math.alg.linear_functions.parallel_line_slope_equality","parallel_line_slope_equality",["PV2-MIX-ALG-09","PV2-DR-GEO-lines_angles_triangles-2-09"],"Identify or apply equal slopes of nonvertical parallel lines; do not merge with perpendicular slope or distinct-line classification."],
    ["math.alg.linear_equations_two_variables.classify_parallel_distinct","classify_parallel_distinct",["D1-ALG-03-Q4","PV2-DR-ALG-linear_equations_two_variables-2-06"],"Compare slopes and intercepts to distinguish parallel distinct lines from coincident lines."],
    ["english.grammar.verbs.past_perfect.past_perfect_prior_event","past_perfect_prior_event",["D1-EN-B2-01-Q1","D1-EN-B2-01-Q4","D1-EN-B2-01-Q5","R13-RW-054","R13-RW-102","R13-EF-023"],"Select past perfect for completion preceding a past reference event; SAT writing context and grammar exercises remain separate source roles."],
    ["math.adv.exponential_functions.recognize_constant_ratio_model","recognize_constant_ratio_model",["PV2-DR-ADV-exponential_functions-2-01","PV2-DR-ADV-nonlinear_functions-2-01"],"Recognize an exponential model from constant positive ratios at equal input steps; assumptions must remain explicit in instruction."],
    ["math.adv.rational_expressions_equations.cancel_common_factor_preserve_domain","cancel_common_factor_preserve_domain",["D1-ADV-05-Q2","PV2-MIX-ADV-05","PV2-DR-ADV-equivalent_expressions-2-04","PV2-DR-ADV-rational_expressions_equations-1-03"],"Factor and cancel a common nonzero factor while preserving the original excluded values."],
    ["math.adv.exponential_functions.solve_exponential_common_base","solve_exponential_common_base",["D1-ADV-04-Q3","PV2-MIX-ADV-10","PV2-TIMED-1-09","PV2-DR-ADV-exponential_functions-2-08","PV2-DR-ADV-nonlinear_equations_systems-1-02"],"Express both sides using a common positive base different from one, then equate exponents."],
    ["math.adv.radicals_and_radical_equations.radical_equation_check_extraneous","radical_equation_check_extraneous",["PV2-MIX-ADV-14","PV2-TIMED-2-13","PV2-DR-ADV-nonlinear_equations_systems-2-04","PV2-DR-ADV-radicals_and_radical_equations-1-05","PV2-DR-ADV-radicals_and_radical_equations-1-10","PV2-DR-ADV-radicals_and_radical_equations-2-03","PV2-DR-ADV-radicals_and_radical_equations-2-09","PV2-DR-ADV-radicals_and_radical_equations-2-10"],"Solve by squaring with domain and sign constraints and reject extraneous candidates using the original equation."],
    ["math.adv.rational_expressions_equations.rational_domain_excluded_value","rational_domain_excluded_value",["D1-ADV-05-Q1","PV2-DR-ADV-nonlinear_functions-2-03","PV2-DR-ADV-rational_expressions_equations-1-01","PV2-DR-ADV-rational_expressions_equations-2-07"],"Exclude the zero of a single linear denominator; symbolic k and numerical roots require the same domain rule."],
    ["math.adv.rational_expressions_equations.solve_rational_equation_cross_multiply","solve_rational_equation_cross_multiply",["D1-ADV-05-Q4","PV2-DR-ADV-nonlinear_equations_systems-2-05","PV2-DR-ADV-rational_expressions_equations-1-04","PV2-DR-ADV-rational_expressions_equations-1-06","PV2-DR-ADV-rational_expressions_equations-1-08","PV2-DR-ADV-rational_expressions_equations-2-03","PV2-DR-ADV-rational_expressions_equations-2-04","PV2-DR-ADV-rational_expressions_equations-2-08","PV2-MIX-ADV-11","PV2-TIMED-2-12"],"Exclude denominator zeros, cross multiply the equality, solve the resulting linear equation, and verify the solution."],
    ["math.alg.linear_functions.evaluate_linear_function","evaluate_linear_function",["D1-ALG-02-Q2","D1-ALG-03-Q3","PV2-DR-ALG-linear_functions-1-04","PV2-MIX-ALG-17"],"Substitute a supplied input into an explicit linear expression and evaluate."],
    ["math.alg.linear_functions.slope_from_two_points","slope_from_two_points",["D1-ALG-03-Q1","D1-PSD-04-Q3","PV2-DR-ALG-linear_equations_two_variables-1-05","PV2-DR-ALG-linear_equations_two_variables-2-08","PV2-DR-ALG-linear_functions-2-03","PV2-MIX-ALG-05","PV2-TIMED-1-02","R13-SM-006","R13-SM-007"],"Divide the consistent change in y by nonzero change in x; the fitted line, rate and coordinate contexts share this computation."],
    ["math.psd.percentages.compound_opposite_percentage_changes","compound_opposite_percentage_changes",["D1-PSD-02-Q4","PV2-DR-ADV-exponential_functions-2-06","PV2-DR-PSD-percentages-2-02","PV2-DR-PSD-percentages-2-04"],"Multiply successive percentage factors, not signed percentage changes; final value versus net change is an output distinction."],
    ["math.psd.sampling_margin_of_error.random_sample_generalization","random_sample_generalization",["D1-PSD-07-Q2","PV2-DR-PSD-sampling_margin_of_error-1-02","PV2-DR-PSD-sampling_margin_of_error-1-07","PV2-DR-PSD-sampling_margin_of_error-2-07","PV2-MIX-PSD-17"],"Recognize random selection from the target population as support for population inference, not causation."],
    ["math.psd.observational_studies_experiments.association_not_causation","association_not_causation",["D1-PSD-07-Q3","PV2-DR-PSD-observational_studies_experiments-1-07","PV2-DR-PSD-observational_studies_experiments-2-08","PV2-DR-PSD-two_variable_data_scatterplots-1-09"],"An association alone cannot establish causal effect, regardless of its strength or sample size."],
    ["math.alg.linear_equations_two_variables.intercept_from_point_slope","intercept_from_point_slope",["PV2-DR-ALG-linear_equations_two_variables-1-06","PV2-MIX-ALG-07"],"Use b=y−mx from a known point and slope; a complete line equation additionally substitutes that intercept."],
    ["math.alg.linear_functions.interpret_slope_rate","interpret_slope_rate",["PV2-DR-ALG-linear_equations_two_variables-1-08","PV2-DR-ALG-linear_functions-1-07"],"Interpret slope in contextual output units per input unit, distinguishing rate from initial amount."],
    ["math.alg.linear_equations_two_variables.perpendicular_negative_reciprocal","perpendicular_negative_reciprocal",["PV2-DR-ALG-linear_equations_two_variables-1-09","PV2-MIX-ALG-10","PV2-TIMED-2-02"],"Compute perpendicular slope as negative reciprocal for finite nonzero slopes."],
    ["math.alg.linear_functions.intercept_from_two_points","intercept_from_two_points",["PV2-DR-ALG-linear_equations_two_variables-2-03","PV2-DR-ALG-linear_functions-1-06","PV2-DR-ALG-linear_functions-1-10","PV2-DR-ALG-linear_functions-2-05","R13-SM-020"],"Compute slope from two points and recover b or f(0) using either point."],
    ["math.alg.linear_functions.equalize_linear_models","equalize_linear_models",["PV2-DR-ALG-linear_functions-1-08","PV2-DR-ALG-linear_functions-2-08","PV2-DR-ALG-systems_of_equations-2-09"],"Equate two affine expressions to find the input at their intersection or equal cost."],
    ["math.adv.equivalent_expressions.binomial_product_coefficient_sum","binomial_product_coefficient_sum",["PV2-DR-ADV-equivalent_expressions-2-02","PV2-DR-ADV-polynomial_functions-1-07"],"Expand two monic linear factors and identify the middle coefficient as the sum of their constants."],
    ["math.adv.rational_expressions_equations.distinguish_factor_from_addend","distinguish_factor_from_addend",["PV2-DR-ADV-equivalent_expressions-2-06","PV2-DR-ADV-rational_expressions_equations-1-07"],"Cancel nonzero common multiplicative factors only, never an isolated summand."],
    ["math.adv.rational_expressions_equations.preserve_original_domain","preserve_original_domain",["PV2-DR-ADV-equivalent_expressions-2-07","PV2-DR-ADV-rational_expressions_equations-1-09","PV2-DR-ADV-rational_expressions_equations-2-06"],"Retain excluded denominator zeros even after algebraic cancellation; an apparent removable hole is not an allowed input."],
    ["math.adv.exponential_functions.exponential_initial_value","exponential_initial_value",["PV2-DR-ADV-exponential_functions-1-03","PV2-DR-ADV-nonlinear_functions-1-06"],"Evaluate an exponential expression at zero using a nonzero base raised to power zero."],
    ["math.adv.exponential_functions.recognize_constant_percentage_change","recognize_constant_percentage_change",["PV2-DR-ADV-exponential_functions-1-05","PV2-DR-ADV-nonlinear_functions-2-08"],"Recognize constant proportional change per equal interval as an exponential model rather than constant additive change."],
    ["math.adv.rational_expressions_equations.rational_equation_domain_first","rational_equation_domain_first",["PV2-DR-ADV-nonlinear_equations_systems-1-07","PV2-DR-ADV-rational_expressions_equations-2-01"],"Identify all original denominator zeros before transforming a rational equation."],
    ["math.adv.quadratics.horizontal_tangent_vertex_value","horizontal_tangent_vertex_value",["PV2-DR-ADV-nonlinear_equations_systems-2-10","PV2-DR-ADV-quadratics-2-10"],"For the given upward-opening parabola, a unique horizontal intersection occurs at its minimum vertex value."],
    ["math.adv.radicals_and_radical_equations.radical_domain_lower_endpoint","radical_domain_lower_endpoint",["PV2-DR-ADV-nonlinear_functions-1-08","PV2-DR-ADV-radicals_and_radical_equations-1-06"],"Require the radicand x−c to be nonnegative and identify the least allowed x."],
    ["math.geo.circles.degrees_to_radians","degrees_to_radians",["PV2-DR-GEO-circles-1-04","PV2-MIX-GEO-20","R13-SM-060"],"Convert degrees to radians by multiplying by pi/180; source topics differ but the operation is identical."],
    ["english.grammar.prepositions.time.duration_preposition_for","duration_preposition_for",["D1-EN-B1-01-Q5","R13-EF-020"],"Use for before a duration rather than a starting point, regardless of tense."],
    ["math.geo.area_volume.triangle_area","triangle_area",["D1-GEO-02-Q2","PV2-DR-GEO-area_volume-2-02","PV2-MIX-GEO-03","R13-FM-029"],"Compute half the product of a given base and perpendicular height."],
    ["math.geo.lines_angles_triangles.triangle_angle_sum","triangle_angle_sum",["D1-GEO-01-Q3","PV2-DR-GEO-lines_angles_triangles-1-03","PV2-MIX-GEO-12","R13-FM-030"],"Subtract the two given interior angles from 180 degrees to determine the third."],
]

# Equal labels do not establish equal learning objectives.
NORMALIZATION_AUTHOR_SEPARATIONS = [
    ["factor_quadratic_integer_roots",["D1-ADV-02-Q2","PV2-DR-ADV-polynomial_functions-1-04","PV2-TIMED-1-06"],"Solving for both zeros, identifying one factor and expanding the expression into factored form have different output requirements; review objective split rather than merge."],
    ["recognize_quadratic_graph_shape",["D1-ADV-08-Q1","PV2-DR-ADV-nonlinear_functions-2-02","PV2-DR-PSD-two_variable_data_scatterplots-1-02"],"A known y=x² graph is a parabola; a U-shaped scatterplot only suggests a quadratic model. Distinguish exact graph identification from model selection."],
    ["parameter_from_known_solution",["PV2-DR-ALG-linear_equations-1-10","PV2-DR-ALG-linear_equations-2-10","PV2-DR-ALG-systems_of_equations-2-10"],"A known solution of one equation gives direct substitution, but a system with only x specified requires recovering y first. Preserve separate task complexity until granular review."],
    ["unit_circle_sine_special_angle",["D1-GEO-03-Q4","PV2-DR-GEO-circles-1-10"],"Direct sine of a special angle and extracting a unit-circle coordinate expressed in radians require different representations; retain separate candidates pending transfer review."],
]


def normalized_knowledge_projection(micro_rows, evidence, flags, roles, fingerprints, groups=NORMALIZATION_AUTHOR_GROUPS, separations=()):
    aliases = {}
    accepted_sources = set()
    proposals = []
    for target, objective, expected_ids, rationale in groups:
        if target not in micro_rows or not rationale.strip() or len(expected_ids) != len(set(expected_ids)):
            raise ValueError("Invalid author normalization target: " + target)
        expected = set(expected_ids)
        actual = {qid for qid, review in evidence.items() if review["objective"] == objective}
        if expected != actual:
            raise ValueError("Normalization review membership changed: " + target)
        source_ids = {evidence[qid]["microSkillId"] for qid in expected}
        if target not in source_ids or len(source_ids) < 2 or source_ids.intersection(accepted_sources):
            raise ValueError("Invalid or overlapping normalization proposal: " + target)
        if {qid for mid in source_ids for qid in micro_rows[mid]} != expected:
            raise ValueError("Partial candidate merge forbidden: " + target)
        accepted_sources.update(source_ids)
        for mid in sorted(source_ids - {target}):
            aliases[mid] = target
        proposals.append({"canonicalCandidateId": target, "objective": objective,
                          "sourceCandidateIds": sorted(source_ids), "questionIds": sorted(expected),
                          "rationale": rationale, "status": "AUTHOR_PROPOSED_PENDING_INDEPENDENT"})
    separate_reviews = []
    held_sources = set()
    for objective, expected_ids, rationale in separations:
        expected = set(expected_ids)
        actual = {qid for qid, review in evidence.items() if review["objective"] == objective}
        if actual != expected or len(expected_ids) != len(expected) or not rationale.strip():
            raise ValueError("Separation review membership changed: " + objective)
        source_ids = {evidence[qid]["microSkillId"] for qid in expected}
        if len(source_ids) < 2 or source_ids.intersection(accepted_sources | held_sources):
            raise ValueError("Invalid or overlapping separation proposal: " + objective)
        held_sources.update(source_ids)
        separate_reviews.append({"objective": objective, "sourceCandidateIds": sorted(source_ids),
                                 "questionIds": sorted(expected), "rationale": rationale,
                                 "status": "AUTHOR_KEEP_SEPARATE_PENDING_GRANULARITY_REVIEW"})
    objective_sources = defaultdict(set)
    for review in evidence.values():
        objective_sources[review["objective"]].add(review["microSkillId"])
    cross_objectives = {obj for obj, mids in objective_sources.items() if len(mids) > 1}
    reviewed_objectives = {p["objective"] for p in proposals} | {p["objective"] for p in separate_reviews}
    if not reviewed_objectives <= cross_objectives:
        raise ValueError("Normalization decision must refer to a cross-candidate objective")
    pending_objectives = sorted(cross_objectives - reviewed_objectives)
    if set(aliases).intersection(aliases.values()):
        raise ValueError("Chained aliases forbidden")
    projected = defaultdict(list)
    projected_evidence = {}
    registry = defaultdict(set)
    for mid, ids in sorted(micro_rows.items()):
        target = aliases.get(mid, mid)
        registry[target].add(mid)
        for qid in ids:
            projected[target].append(qid)
            review = evidence[qid]
            projected_evidence[qid] = {**review, "microSkillId": target,
                "topicId": evidence[micro_rows[target][0]]["topicId"]}
    matrix = knowledge_coverage_matrix(projected, projected_evidence, flags, roles, fingerprints)
    if len(projected) != len(micro_rows) - len(aliases):
        raise ValueError("Normalization candidate conservation failed")
    return {"schemaVersion": "micro-skill-normalization-proposal-v1",
            "status": "AUTHOR_PROPOSED_PENDING_INDEPENDENT_NO_RUNTIME_MIGRATION",
            "summary": {"sourceCandidates": len(micro_rows), "projectedCandidates": len(projected),
                        "authorProposedGroups": len(proposals), "proposedAliases": len(aliases),
                        "conservedQuestions": sum(len(ids) for ids in projected.values()),
                        "authorSeparateGroups": len(separate_reviews),
                        "sameObjectiveCrossCandidateGroups": len(cross_objectives),
                        "authorDispositionGroups": len(reviewed_objectives),
                        "unreviewedSameObjectiveGroups": len(pending_objectives),
                        "independentlyApprovedAliases": 0},
            "authorProposals": proposals,
            "authorSeparationProposals": separate_reviews,
            "unreviewedSameObjectiveLabels": pending_objectives,
            "candidateAliases": dict(sorted(aliases.items())),
            "candidateRegistry": [{"canonicalCandidateId": target, "sourceCandidateIds": sorted(sources),
                                    "questionIds": sorted(projected[target])}
                                   for target, sources in sorted(registry.items())],
            "projectedKnowledgeCoverageMatrix": matrix}


def normalization_self_test():
    evidence = {"a": {"microSkillId": "t.same", "objective": "same", "topicId": "t"},
                "b": {"microSkillId": "u.same", "objective": "same", "topicId": "u"}}
    rows = {"t.same": ["a"], "u.same": ["b"]}
    flags = {q: teaching_flags({}) for q in evidence}
    roles = {"a": "guided_learning", "b": "diagnostic"}
    fingerprints = {"a": "same-exact", "b": "same-exact"}
    group = [("t.same", "same", ["a", "b"], "reviewed test equivalence")]
    result = normalized_knowledge_projection(rows, evidence, flags, roles, fingerprints, group)
    assert result["candidateAliases"] == {"u.same": "t.same"}
    assert result["summary"]["conservedQuestions"] == 2
    assert result["summary"]["independentlyApprovedAliases"] == 0
    assert result["projectedKnowledgeCoverageMatrix"]["rows"][0]["guidedDistinctExactTasks"] == 1
    hold = [("same", ["a", "b"], "distinct learning outcomes")]
    kept = normalized_knowledge_projection(rows, evidence, flags, roles, fingerprints, [], hold)
    assert kept["candidateAliases"] == {}
    assert kept["summary"]["authorSeparateGroups"] == 1
    assert kept["summary"]["projectedCandidates"] == 2
    assert kept["summary"]["unreviewedSameObjectiveGroups"] == 0
    assert kept["summary"]["independentlyApprovedAliases"] == 0
    assert kept["authorSeparationProposals"][0]["status"] == "AUTHOR_KEEP_SEPARATE_PENDING_GRANULARITY_REVIEW"
    pending = normalized_knowledge_projection(rows, evidence, flags, roles, fingerprints, [])
    assert pending["unreviewedSameObjectiveLabels"] == ["same"]
    for merges, holds in ((group, hold), ([], hold + hold), ([], [("same", ["a"], "incomplete")])):
        try:
            normalized_knowledge_projection(rows, evidence, flags, roles, fingerprints, merges, holds)
        except ValueError:
            pass
        else:
            raise AssertionError("Unsafe separation review must fail closed")
    for invalid in ([("t.same", "same", ["a"], "partial")], group + group):
        try:
            normalized_knowledge_projection(rows, evidence, flags, roles, fingerprints, invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("Unsafe normalization proposal must fail closed")


def knowledge_coverage_self_test():
    p = {"en": "example", "ru": "пример", "kk": "мысал"}
    flags = teaching_flags({"pedagogy": {"concept": p, "steps": [p, p], "progressive_hints": [p, p, p],
                                       "mnemonic": p, "transfer": {"prompt": p, "solution": p, "answer": "0"}}})
    assert flags["theory"] and flags["workedExample"] and flags["progressiveHints"] and flags["transfer"]
    assert not flags["activeRecall"] and not flags["errorClinic"]
    assert not teaching_flags({"pedagogy": {"steps": [p]}})["workedExample"]
    evidence = {"a": {"objective": "same", "topicId": "t"},
                "b": {"objective": "same", "topicId": "t"},
                "c": {"objective": "same", "topicId": "u"}}
    result = knowledge_coverage_matrix({"t.same": ["a", "b"], "u.same": ["c"]}, evidence,
               {q: flags for q in evidence}, {"a": "guided_learning", "b": "diagnostic", "c": "timed_learning"},
               {"a": "identical", "b": "identical", "c": "identical"})
    assert result["summary"]["auditedQuestions"] == 3
    assert result["summary"]["candidatesWithoutGuidedItems"] == 1
    assert result["summary"]["sameObjectiveCrossCandidateReviewGroups"] == 1
    assert result["summary"]["exactTaskCrossCandidateReviewGroups"] == 1
    assert result["summary"]["independentlyQualifiedCandidates"] == 0
    assert result["rows"][0]["guidedDistinctExactTasks"] == 1
    assert result["rows"][1]["teachingDimensions"]["theory"]["status"] == "NO_GUIDED_ITEM"
    try:
        knowledge_coverage_matrix({"t.same": ["a", "a"]}, evidence, {q: flags for q in evidence}, {}, {})
    except ValueError:
        pass
    else:
        raise AssertionError("Duplicate question assignment must fail closed")


def build():
    inventory = audit()
    rows = inventory["rows"]
    banks = re.findall(r'new Bank\("([^"]+)","([^"]+)","([^"]+)",(\d+)\)',
                       SOURCE.read_text(encoding="utf-8"))
    question_index = defaultdict(list)
    question_metrics = {}
    teaching_metrics = {}
    question_banks = {}
    fingerprints = {}
    micro_evidence = {}
    review_sources = {}
    source_digests = {}
    seen = set()
    for bank, _, filename, expected in banks:
        path = ROOT / "practice/question_bank" / filename
        data = path.read_bytes()
        source_digests[str(path.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
        questions = json.loads(data)["questions"]
        if len(questions) != int(expected):
            raise ValueError("Bank count mismatch: " + bank)
        for q in questions:
            qid = q["id"]
            if qid in seen or not qid:
                raise ValueError("Duplicate or empty question ID: " + qid)
            seen.add(qid)
            skill = q.get("skill", "").strip() or "other"
            question_index[(bank, skill)].append(qid)
            fingerprints[qid] = duplicate_fingerprint(q)
            review_sources[qid] = {"bank": bank, "sourceFile": str(path.relative_to(ROOT)),
                "questionSha256": hashlib.sha256(json.dumps(q, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()}
            if qid in MICROSKILL_PILOT:
                objective, rationale, stem, given, answer = MICROSKILL_PILOT[qid]
                actual = [q.get("stem_en") or (q.get("stem") or {}).get("en", ""),
                          q.get("given") or "", q.get("answer", q.get("answer_en", ""))]
                if qid.startswith("R13-RW-"):
                    actual = [q["passage_en"] + "\n" + q["prompt_en"],
                              json.dumps(q["options_en"], ensure_ascii=False, separators=(",", ":")),
                              q["answer_en"]]
                    if q["options_en"].count(q["answer_en"]) != 1 or q["key"] not in ("A", "B", "C", "D") or q["options_en"][ord(q["key"]) - ord("A")] != q["answer_en"]:
                        raise ValueError("Invalid RW answer key: " + qid)
                if qid.startswith("CS-"):
                    options = q.get("options_en", [])
                    actual = [q["stem"]["en"],
                              json.dumps(options, ensure_ascii=False, separators=(",", ":")),
                              q.get("answer", q.get("answer_en", ""))]
                    if options and (options.count(actual[2]) != 1 or q["key"] not in ("A", "B", "C", "D") or options[ord(q["key"]) - ord("A")] != actual[2]):
                        raise ValueError("Invalid CS answer key: " + qid)
                if qid.startswith(("PV2-DR-ALG-", "PV2-DR-ADV-", "PV2-DR-PSD-", "PV2-DR-GEO-", "PV2-MIX-", "PV2-TIMED-", "D1-")):
                    options = q.get("options_en", [])
                    actual = [q["stem_en"], json.dumps([q.get("given") or "", options], ensure_ascii=False, separators=(",", ":")),
                              q.get("answer", q.get("answer_en", ""))]
                    if options and (options.count(actual[2]) != 1 or q["key"] not in ("A", "B", "C", "D") or options[ord(q["key"]) - ord("A")] != actual[2]):
                        raise ValueError("Invalid math drill answer key: " + qid)
                if actual != [stem, given, answer]:
                    raise ValueError("Stale micro-skill author evidence: " + qid)
                micro_evidence[qid] = {"objective": objective, "workedKeyCheck": rationale,
                                       "status": "AUTHOR_REVIEWED_PENDING_INDEPENDENT"}
            teaching_metrics[qid] = teaching_flags(q)
            question_banks[qid] = bank
            p = q.get("pedagogy") or {}
            h = p.get("progressive_hints") or []
            t = p.get("transfer") or {}
            question_metrics[qid] = {"extra": int(bool(p)),
                "hints": int(len(h) == 3 and all(localized(x) for x in h)),
                "mnemonic": int(localized(p.get("mnemonic"))),
                "recall": int(localized(p.get("recall_prompt"))),
                "transfer": int(bool(localized(t.get("prompt")) and localized(t.get("solution")) and str(t.get("answer", "")).strip()))}
    for path in (SOURCE, Path(__file__), ROOT / "scripts/audit_skill_coverage.py",
                 ROOT / "mvc/src/main/java/kz/knowledgeacademy/learning/KnowledgeGalaxy.java",
                 ROOT / "scripts/validate_canonical_bank.py"):
        source_digests[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()

    # Exact duplicates retain historical IDs but do not add independent task capacity.
    duplicate_sets = defaultdict(list)
    for qid, fingerprint in fingerprints.items():
        duplicate_sets[fingerprint].append(qid)
    duplicate_clusters = sorted(sorted(ids) for ids in duplicate_sets.values() if len(ids) > 1)
    if any(frozenset(ids) not in KNOWN_EXACT_DUPLICATES for ids in duplicate_clusters):
        raise ValueError("Unregistered exact duplicate cluster")
    # MASTERY-R2C.2: fail closed if runtime aliases diverge from observed exact duplicates.
    mastery_source = ROOT / "mvc/src/main/java/kz/knowledgeacademy/learning/MasteryService.java"
    source_digests[str(mastery_source.relative_to(ROOT))] = hashlib.sha256(mastery_source.read_bytes()).hexdigest()
    alias_block = re.search(r'EXACT_TASK_ALIASES\s*=\s*Map\.of\((.*?)\);', mastery_source.read_text(encoding="utf-8"), re.S)
    if alias_block is None:
        raise ValueError("Runtime exact-task alias registry missing")
    alias_pairs = re.findall(r'"([^"]+)"\s*,\s*"([^"]+)"', alias_block.group(1))
    aliases = dict(alias_pairs)
    if len(aliases) != len(alias_pairs) or set(aliases).intersection(aliases.values()):
        raise ValueError("Invalid or chained runtime duplicate aliases")
    runtime_clusters = defaultdict(set)
    for alias, canonical in aliases.items():
        runtime_clusters[canonical].update((alias, canonical))
    if {frozenset(ids) for ids in runtime_clusters.values()} != {frozenset(ids) for ids in duplicate_clusters}:
        raise ValueError("Runtime duplicate aliases diverge from canonical exact duplicate clusters")
    def capacity(ids):
        distinct = len({fingerprints[qid] for qid in ids})
        return {"questionIds": sorted(ids), "registeredItems": len(ids),
                "distinctExactTasks": distinct, "minimumIndependentTasks": 3,
                "missingDistinctTasks": max(0, 3 - distinct),
                "status": "INSUFFICIENT_INVENTORY" if distinct < 3 else "INVENTORY_ONLY_NOT_MASTERY"}
    groups = []
    parents = defaultdict(list)
    topic_rows = defaultdict(list)
    micro_rows = defaultdict(list)
    unmapped_questions = []
    gaps = []
    for row in rows:
        bank, skill, count = row["bank"], row["skill"], row["items"]
        ids = sorted(question_index.pop((bank, skill)))
        if len(ids) != count:
            raise ValueError("Source group count mismatch")
        gid = raw_id(bank, skill)
        parent = topic_candidate(bank, skill)
        split = SPLIT_CANDIDATES.get((bank, skill), {})
        if split and set(split) != set(ids):
            raise ValueError("Split mapping must cover exact source IDs: " + gid)
        entry = {
            "rawGroupId": gid, "bank": bank, "rawSkill": skill,
            "candidateTopicId": parent, "semanticStatus": "PENDING_REVIEW",
            "questionTopicCandidates": split,
            "splitRequired": bool(split),
            "questionIds": ids,
            "items": count,
            "masteryInventory": capacity(ids),
            "coverage": {metric: {"present": row.get(metric, 0),
                                  "missing": count - row.get(metric, 0)}
                         for metric in METRICS},
        }
        if skill == "other":
            entry["sourceSkillMissingOrOther"] = True
        groups.append(entry)
        for qid in ids:
            candidate = split.get(qid, parent)
            if candidate is None:
                unmapped_questions.append(qid)
            else:
                if gid not in parents[candidate]:
                    parents[candidate].append(gid)
                topic_rows[candidate].append((bank, qid))
                if qid in micro_evidence:
                    review = micro_evidence[qid]
                    micro_id = candidate + "." + review["objective"]
                    review.update({"microSkillId": micro_id, "topicId": candidate,
                                   "questionId": qid, "rawGroupId": gid})
                    micro_rows[micro_id].append(qid)
        missing = {k: v["missing"] for k, v in entry["coverage"].items() if v["missing"]}
        # A small raw group is a review signal, not a proven under-covered skill.
        if count <= 2 or missing or (not parent and not split):
            gaps.append({"rawGroupId": gid, "candidateTopicId": parent,
                         "items": count, "structuralMissing": missing,
                         "smallGroupReview": count <= 2,
                         "topicMappingPending": parent is None and not split})
    if question_index or len({g["rawGroupId"] for g in groups}) != len(groups):
        raise ValueError("Unmapped source group or group ID collision")
    if sum(g["items"] for g in groups) != len(seen):
        raise ValueError("Question conservation failed")
    for metric in METRICS:
        if sum(g["coverage"][metric]["present"] for g in groups) != inventory["totals"].get(metric, 0):
            raise ValueError("Coverage reconciliation failed: " + metric)
    counts = Counter(g["bank"] for g in groups)
    # Topic rollups are exact item projections, never averages of group percentages.
    # Diagnostic and timed roles are not evidence of mastery or lesson availability.
    roles = {"dm": "diagnostic", "de": "diagnostic", "pi": "diagnostic",
             "tm": "timed_learning", "mm": "mixed_learning"}
    topic_coverage = []
    assigned = set()
    for topic, items in sorted(topic_rows.items()):
        metrics = Counter()
        role_counts = Counter()
        for bank, qid in items:
            if qid in assigned:
                raise ValueError("Duplicate topic assignment: " + qid)
            assigned.add(qid)
            metrics.update(question_metrics[qid])
            role_counts[roles.get(bank, "guided_learning")] += 1
        topic_coverage.append({"topicId": topic, "items": len(items),
            "questionIds": sorted(qid for _, qid in items),
            "roleCounts": dict(sorted(role_counts.items())),
            "coverage": {metric: {"present": metrics[metric],
                                  "missing": len(items) - metrics[metric]}
                         for metric in METRICS},
            "qualification": "TOPIC_CANDIDATE_ONLY"})
    if assigned.intersection(unmapped_questions) or assigned.union(unmapped_questions) != seen:
        raise ValueError("Topic question conservation failed")
    if unmapped_questions:
        raise ValueError("Missing topic candidates; classify new source items explicitly: " + ", ".join(sorted(unmapped_questions)))
    for metric in METRICS:
        if sum(t["coverage"][metric]["present"] for t in topic_coverage) != inventory["totals"].get(metric, 0):
            raise ValueError("Topic coverage reconciliation failed: " + metric)
    if set(micro_evidence) != set(MICROSKILL_PILOT):
        raise ValueError("Micro-skill pilot inventory mismatch")
    knowledge_matrix = knowledge_coverage_matrix(micro_rows, micro_evidence, teaching_metrics,
        {qid: roles.get(bank, "guided_learning") for qid, bank in question_banks.items()}, fingerprints)
    normalization = normalized_knowledge_projection(micro_rows, micro_evidence, teaching_metrics,
        {qid: roles.get(bank, "guided_learning") for qid, bank in question_banks.items()}, fingerprints, separations=NORMALIZATION_AUTHOR_SEPARATIONS)
    # R3B.5 closes equal-label triage only, not independent semantic review.
    normalization_summary = normalization["summary"]
    if normalization_summary["unreviewedSameObjectiveGroups"]:
        raise ValueError("New cross-candidate objective requires explicit author disposition")
    if normalization_summary["authorDispositionGroups"] != normalization_summary["sameObjectiveCrossCandidateGroups"]:
        raise ValueError("Incomplete normalization review accounting")
    micro_coverage = []
    for micro_id, ids in sorted(micro_rows.items()):
        metrics = Counter()
        for qid in ids:
            metrics.update(question_metrics[qid])
        micro_coverage.append({"microSkillId": micro_id, "items": len(ids),
            "questionIds": sorted(ids),
            "coverage": {metric: {"present": metrics[metric], "missing": len(ids) - metrics[metric]}
                         for metric in METRICS},
            "masteryInventory": capacity(ids),
            "qualification": "AUTHOR_PILOT_ONLY"})
    # Bind review decisions to the full localized question and candidate objective.
    # Do not pre-fill approvals or promote author evidence to qualified registry.
    independent_review_items = []
    for qid, review in sorted(micro_evidence.items()):
        record = {**review_sources[qid], "questionId": qid,
                  "rawGroupId": review["rawGroupId"], "candidateTopicId": review["topicId"],
                  "candidateMicroSkillId": review["microSkillId"],
                  "objective": review["objective"], "workedKeyCheck": review["workedKeyCheck"]}
        record["reviewInputSha256"] = hashlib.sha256(json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        record.update({"decision": "PENDING", "reviewer": None, "reviewedAt": None,
                       "checks": {"keyCorrect": None, "localizedMeaningEquivalent": None,
                                  "objectiveMatchesTask": None, "microSkillEquivalence": None,
                                  "difficultyConsistent": None, "pedagogicalQuality": None},
                       "reviewRationale": None})
        independent_review_items.append(record)
    raw_short = [g for g in groups if g["masteryInventory"]["missingDistinctTasks"]]
    micro_short = [m for m in micro_coverage if m["masteryInventory"]["missingDistinctTasks"]]
    return {
        "schemaVersion": "skill-taxonomy-candidate-v1",
        "status": "STRUCTURAL_ONLY_SEMANTIC_REVIEW_REQUIRED",
        "sourceSha256": dict(sorted(source_digests.items())),
        "summary": {"banks": len(banks), "questions": len(seen),
                    "rawGroups": len(groups), "rawGroupsByBank": dict(sorted(counts.items())),
                    "candidateTopics": len(parents),
                    "topicMappedRawGroups": sum(g["candidateTopicId"] is not None for g in groups),
                    "topicUnmappedRawGroups": sum(g["candidateTopicId"] is None and not g["questionTopicCandidates"] for g in groups),
                    "topicAssignedQuestions": len(assigned),
                    "topicUnmappedQuestions": len(unmapped_questions),
                    "explicitSplitGroups": sum(g["splitRequired"] for g in groups),
                    "explicitSplitQuestions": sum(len(g["questionTopicCandidates"]) for g in groups),
                    "semanticAcceptedGroups": 0,
                    "exactDuplicateClusters": len(duplicate_clusters),
                    "runtimeDuplicateAliasParity": "PASS",
                    "distinctExactTasks": len(duplicate_sets),
                    "rawMasteryInventoryShortGroups": len(raw_short),
                    "rawMasteryInventoryMissingTasks": sum(g["masteryInventory"]["missingDistinctTasks"] for g in raw_short),
                    "authorMicroSkillInventoryShortGroups": len(micro_short),
                    "authorMicroSkillInventoryMissingTasks": sum(m["masteryInventory"]["missingDistinctTasks"] for m in micro_short),
                    "microSkillAuthorReviewedQuestions": len(micro_evidence),
                    "microSkillAuthorReviewedRawGroups": sum(all(qid in micro_evidence for qid in g["questionIds"]) for g in groups),
                    "microSkillCandidates": len(micro_coverage),
                    "smallRawGroups": sum(g["items"] <= 2 for g in groups),
                    "galaxyNodes": inventory["galaxy_nodes"],
                    "structuralTotals": inventory["totals"]},
        "candidateTopics": [{"topicId": topic, "rawGroupIds": sorted(members)}
                            for topic, members in sorted(parents.items())],
        "topicCoverage": topic_coverage,
        "microSkillAuthorEvidence": [micro_evidence[qid] for qid in sorted(micro_evidence)],
        "microSkillCoveragePilot": micro_coverage,
        "canonicalKnowledgeCoverageMatrix": knowledge_matrix,
        "normalizationProposal": normalization,
        "independentReviewManifest": {"schemaVersion": "micro-skill-review-input-v1",
            "status": "PENDING_INDEPENDENT_REVIEW", "items": independent_review_items},
        "masteryInventoryAudit": {"status": "CAPACITY_ONLY_NO_RUNTIME_MIGRATION",
            "duplicateClusters": duplicate_clusters,
            "rawShortGroups": [{"rawGroupId": g["rawGroupId"], **g["masteryInventory"]} for g in raw_short],
            "authorMicroSkillShortGroups": [{"microSkillId": m["microSkillId"], **m["masteryInventory"]} for m in micro_short]},
        "rawGroups": groups,
        "reviewQueue": sorted(gaps, key=lambda g: (g["items"], g["rawGroupId"])),
        # Structural gaps are not a substitute for the complete semantic review backlog.
        # Preserve the legacy reviewQueue contract for downstream structural consumers.
        "semanticReviewQueue": [
            {"rawGroupId": g["rawGroupId"], "bank": g["bank"],
             "rawSkill": g["rawSkill"], "candidateTopicId": g["candidateTopicId"],
             "questionIds": g["questionIds"], "questionTopicCandidates": g["questionTopicCandidates"],
             "splitRequired": g["splitRequired"], "semanticStatus": g["semanticStatus"],
             "status": g["semanticStatus"]}
            for g in sorted(groups, key=lambda g: (g["bank"], g["rawGroupId"]))
            if g["semanticStatus"] == "PENDING_REVIEW"
        ],
    }


def self_test():
    knowledge_coverage_self_test()
    normalization_self_test()
    assert topic_candidate("pi", "ALG-01") == topic_candidate("da", "linear_equations")
    assert topic_candidate("dm", "ADV-02") == topic_candidate("dv", "quadratics")
    assert topic_candidate("rw", "transition") == topic_candidate("rw", "transitions")
    assert topic_candidate("rw", "purpose") == topic_candidate("rw", "structure")
    assert topic_candidate("rw", "boundaries") != topic_candidate("rw", "form")
    assert topic_candidate("sm", "maximum") == "math.adv.quadratics"
    assert topic_candidate("sm", "inequality_count") is None
    assert topic_candidate("sm", "simplify") is None
    assert topic_candidate("fm", "fractions") == "math.foundation.fractions"
    assert len(MICROSKILL_PILOT) == 1301
    assert sum(qid.startswith('D1-EN-') for qid in MICROSKILL_PILOT) == 100
    assert sum(qid.startswith('D1-ALG-01-') for qid in MICROSKILL_PILOT) == 5
    assert MICROSKILL_PILOT['D1-EN-B2-02-Q1'][0] != MICROSKILL_PILOT['D1-EN-B2-02-Q3'][0]
    assert sum(qid.startswith(('D1-ADV-', 'D1-ALG-', 'D1-PSD-', 'D1-GEO-')) for qid in MICROSKILL_PILOT) == 125
    assert MICROSKILL_PILOT['D1-ADV-06-Q2'][0] == MICROSKILL_PILOT['D1-ADV-06-Q3'][0]
    assert MICROSKILL_PILOT['D1-PSD-07-Q2'][0] != MICROSKILL_PILOT['D1-PSD-07-Q5'][0]
    assert sum(qid.startswith('PV2-MIX-') for qid in MICROSKILL_PILOT) == 80
    assert sum(qid.startswith('PV2-TIMED-') for qid in MICROSKILL_PILOT) == 44
    assert MICROSKILL_PILOT['PV2-MIX-PSD-14'][0] == MICROSKILL_PILOT['PV2-TIMED-2-18'][0]
    assert MICROSKILL_PILOT['PV2-MIX-ALG-09'][0] != MICROSKILL_PILOT['PV2-MIX-ALG-10'][0]
    assert sum(qid.startswith('PV2-DR-GEO-') for qid in MICROSKILL_PILOT) == 80
    assert MICROSKILL_PILOT['PV2-DR-GEO-area_volume-1-09'][0] == MICROSKILL_PILOT['PV2-DR-GEO-area_volume-2-06'][0]
    assert MICROSKILL_PILOT['PV2-DR-GEO-area_volume-2-05'][0] != MICROSKILL_PILOT['PV2-DR-GEO-area_volume-1-10'][0]
    assert sum(qid.startswith('PV2-DR-PSD-') for qid in MICROSKILL_PILOT) == 140
    assert MICROSKILL_PILOT['PV2-DR-PSD-observational_studies_experiments-1-05'][0] != MICROSKILL_PILOT['PV2-DR-PSD-observational_studies_experiments-1-06'][0]
    assert MICROSKILL_PILOT['PV2-DR-PSD-two_variable_data_scatterplots-1-05'][0] == MICROSKILL_PILOT['PV2-DR-PSD-two_variable_data_scatterplots-2-02'][0]
    assert sum(qid.startswith('PV2-DR-ADV-') for qid in MICROSKILL_PILOT) == 180
    assert MICROSKILL_PILOT['PV2-DR-ADV-radicals_and_radical_equations-2-01'][0] == 'radical_equation_nonnegative_rhs'
    assert MICROSKILL_PILOT['PV2-DR-ADV-absolute_value-1-10'][0] == MICROSKILL_PILOT['PV2-DR-ADV-absolute_value-2-02'][0]
    assert sum(qid.startswith('PV2-DR-ALG-') for qid in MICROSKILL_PILOT) == 100
    assert MICROSKILL_PILOT['PV2-DR-ALG-linear_equations-1-02'][0] == MICROSKILL_PILOT['PV2-DR-ALG-linear_equations-1-09'][0]
    assert MICROSKILL_PILOT['PV2-DR-ALG-linear_equations-1-02'][0] != MICROSKILL_PILOT['PV2-DR-ALG-linear_equations-2-06'][0]
    assert {qid for qid in MICROSKILL_PILOT if qid.startswith('CS-')} == {f'CS-{i:03d}' for i in range(1, 101)}
    assert MICROSKILL_PILOT['CS-025'][0] == MICROSKILL_PILOT['CS-053'][0]
    assert MICROSKILL_PILOT['CS-028'][0] == MICROSKILL_PILOT['CS-073'][0]
    assert MICROSKILL_PILOT['CS-028'][0] != MICROSKILL_PILOT['CS-074'][0]
    assert {qid for qid in MICROSKILL_PILOT if qid.startswith('R13-RW-')} == {f'R13-RW-{i:03d}' for i in range(1, 121)}
    assert MICROSKILL_PILOT['R13-RW-034'][0] == MICROSKILL_PILOT['R13-RW-075'][0]
    assert MICROSKILL_PILOT['R13-RW-034'][0] != MICROSKILL_PILOT['R13-RW-035'][0]
    assert {qid for qid in MICROSKILL_PILOT if qid.startswith('R13-EF-')} == {f'R13-EF-{i:03d}' for i in range(1, 133)}
    assert MICROSKILL_PILOT['R13-EF-017'][0] == MICROSKILL_PILOT['R13-EF-045'][0]
    assert MICROSKILL_PILOT['R13-EF-015'][0] == MICROSKILL_PILOT['R13-EF-087'][0]
    assert MICROSKILL_PILOT['R13-EF-001'][0] == MICROSKILL_PILOT['R13-EF-078'][0]
    assert MICROSKILL_PILOT['R13-EF-015'][0] != MICROSKILL_PILOT['R13-EF-016'][0]
    assert MICROSKILL_PILOT['R13-EF-020'][0] != MICROSKILL_PILOT['R13-EF-022'][0]
    assert MICROSKILL_PILOT['R13-FM-001'][0] != MICROSKILL_PILOT['R13-FM-002'][0]
    assert MICROSKILL_PILOT['R13-SM-016'][0] != MICROSKILL_PILOT['R13-SM-039'][0]
    assert len(CS_TOPICS) == 97
    assert topic_candidate("cs", "sql_left_join_unmatched") == "cs.databases.joins"
    assert topic_candidate("cs", "logic_demorgan_count") == "cs.logic.boolean"
    assert topic_candidate("cs", "ai_train_test_leakage") == "cs.ai.evaluation"
    assert len(MIXED_TIMED_TOPICS["mm"]) == 78
    assert len(MIXED_TIMED_TOPICS["tm"]) == 43
    assert topic_candidate("mm", "Linear model") == "math.psd.two_variable_data_scatterplots"
    assert topic_candidate("tm", "Linear model") == "math.alg.linear_functions"
    assert topic_candidate("mm", "Completing the square") == "math.geo.circles"
    assert len(SAT_MATH_TOPICS) == 48
    assert len(FOUNDATION_TOPICS) == 16
    assert len(set(SPLIT_CANDIDATES[("sm", "inequality_count")].values())) == 2
    assert topic_candidate("pi", "EN-A1-01") == "english.grammar.verbs.be"
    assert topic_candidate("de", "EN-A1-03") is None
    assert len(ENGLISH_FOUNDATION_TOPICS) == 127
    assert len(SPLIT_CANDIDATES[("de", "EN-A1-03")]) == 5
    assert topic_candidate("dm", "ADV-99") is None
    assert raw_id("mm", "Slope") != raw_id("tm", "Slope")
    assert raw_id("mm", "Slope") == raw_id("mm", "Slope")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    result = build()
    pending = {g["rawGroupId"] for g in result["rawGroups"]
               if g["semanticStatus"] == "PENDING_REVIEW"}
    queue = result["semanticReviewQueue"]
    if len(queue) != len(pending) or {g["rawGroupId"] for g in queue} != pending:
        raise ValueError("Semantic review backlog does not conserve pending source groups")
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
