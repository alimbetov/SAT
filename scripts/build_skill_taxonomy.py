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


def build():
    inventory = audit()
    rows = inventory["rows"]
    banks = re.findall(r'new Bank\("([^"]+)","([^"]+)","([^"]+)",(\d+)\)',
                       SOURCE.read_text(encoding="utf-8"))
    question_index = defaultdict(list)
    question_metrics = {}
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
            p = q.get("pedagogy") or {}
            h = p.get("progressive_hints") or []
            t = p.get("transfer") or {}
            question_metrics[qid] = {"extra": int(bool(p)),
                "hints": int(len(h) == 3 and all(localized(x) for x in h)),
                "mnemonic": int(localized(p.get("mnemonic"))),
                "recall": int(localized(p.get("recall_prompt"))),
                "transfer": int(bool(localized(t.get("prompt")) and localized(t.get("solution")) and str(t.get("answer", "")).strip()))}
    for path in (SOURCE, Path(__file__), ROOT / "scripts/audit_skill_coverage.py",
                 ROOT / "mvc/src/main/java/kz/knowledgeacademy/learning/KnowledgeGalaxy.java"):
        source_digests[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()

    groups = []
    parents = defaultdict(list)
    topic_rows = defaultdict(list)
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
                    "smallRawGroups": sum(g["items"] <= 2 for g in groups),
                    "galaxyNodes": inventory["galaxy_nodes"],
                    "structuralTotals": inventory["totals"]},
        "candidateTopics": [{"topicId": topic, "rawGroupIds": sorted(members)}
                            for topic, members in sorted(parents.items())],
        "topicCoverage": topic_coverage,
        "semanticReviewQueue": [{"rawGroupId": g["rawGroupId"], "bank": g["bank"],
                                 "rawSkill": g["rawSkill"], "questionIds": g["questionIds"],
                                 "status": "PENDING_REVIEW"} for g in groups],
        "rawGroups": groups,
        "reviewQueue": sorted(gaps, key=lambda g: (g["items"], g["rawGroupId"])),
        # Structural gaps are not a substitute for the complete semantic review backlog.
        # Preserve the legacy reviewQueue contract for downstream structural consumers.
        "semanticReviewQueue": [
            {"rawGroupId": g["rawGroupId"], "bank": g["bank"],
             "rawSkill": g["rawSkill"], "candidateTopicId": g["candidateTopicId"],
             "questionIds": g["questionIds"], "questionTopicCandidates": g["questionTopicCandidates"],
             "splitRequired": g["splitRequired"], "semanticStatus": g["semanticStatus"]}
            for g in sorted(groups, key=lambda g: (g["bank"], g["rawGroupId"]))
            if g["semanticStatus"] == "PENDING_REVIEW"
        ],
    }


def self_test():
    assert topic_candidate("pi", "ALG-01") == topic_candidate("da", "linear_equations")
    assert topic_candidate("dm", "ADV-02") == topic_candidate("dv", "quadratics")
    assert topic_candidate("rw", "transition") == topic_candidate("rw", "transitions")
    assert topic_candidate("rw", "purpose") == topic_candidate("rw", "structure")
    assert topic_candidate("rw", "boundaries") != topic_candidate("rw", "form")
    assert topic_candidate("sm", "maximum") == "math.adv.quadratics"
    assert topic_candidate("sm", "inequality_count") is None
    assert topic_candidate("sm", "simplify") is None
    assert topic_candidate("fm", "fractions") == "math.foundation.fractions"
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
