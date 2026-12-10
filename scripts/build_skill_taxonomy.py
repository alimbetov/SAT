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
# R2C author micro-skill pilot: explicit task objective + worked key check.
# Evidence is bound to stem, given and key, and is not independent acceptance.
MICROSKILL_PILOT = {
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


def build():
    inventory = audit()
    rows = inventory["rows"]
    banks = re.findall(r'new Bank\("([^"]+)","([^"]+)","([^"]+)",(\d+)\)',
                       SOURCE.read_text(encoding="utf-8"))
    question_index = defaultdict(list)
    question_metrics = {}
    micro_evidence = {}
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
            if qid in MICROSKILL_PILOT:
                objective, rationale, stem, given, answer = MICROSKILL_PILOT[qid]
                actual = [q.get("stem_en") or (q.get("stem") or {}).get("en", ""),
                          q.get("given") or "", q.get("answer", q.get("answer_en", ""))]
                if actual != [stem, given, answer]:
                    raise ValueError("Stale micro-skill author evidence: " + qid)
                micro_evidence[qid] = {"objective": objective, "workedKeyCheck": rationale,
                                       "status": "AUTHOR_REVIEWED_PENDING_INDEPENDENT"}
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
    micro_coverage = []
    for micro_id, ids in sorted(micro_rows.items()):
        metrics = Counter()
        for qid in ids:
            metrics.update(question_metrics[qid])
        micro_coverage.append({"microSkillId": micro_id, "items": len(ids),
            "questionIds": sorted(ids),
            "coverage": {metric: {"present": metrics[metric], "missing": len(ids) - metrics[metric]}
                         for metric in METRICS},
            "qualification": "AUTHOR_PILOT_ONLY"})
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
    assert topic_candidate("pi", "ALG-01") == topic_candidate("da", "linear_equations")
    assert topic_candidate("dm", "ADV-02") == topic_candidate("dv", "quadratics")
    assert topic_candidate("rw", "transition") == topic_candidate("rw", "transitions")
    assert topic_candidate("rw", "purpose") == topic_candidate("rw", "structure")
    assert topic_candidate("rw", "boundaries") != topic_candidate("rw", "form")
    assert topic_candidate("sm", "maximum") == "math.adv.quadratics"
    assert topic_candidate("sm", "inequality_count") is None
    assert topic_candidate("sm", "simplify") is None
    assert topic_candidate("fm", "fractions") == "math.foundation.fractions"
    assert len(MICROSKILL_PILOT) == 232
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
