import unittest
import hw4
from hw3_tests import reduced_data


class TestParse(unittest.TestCase):
    def test_display(self):
        self.assertEqual(hw4.parse_operation_line("display\n"), ("display", []))

    def test_population_total_with_spaces(self):
        self.assertEqual(hw4.parse_operation_line("  population-total  "), ("population-total", []))

    def test_filter_gt(self):
        self.assertEqual(hw4.parse_operation_line("filter-gt: Education.Bachelor's Degree or Higher : 60"),("filter-gt", ["Education.Bachelor's Degree or Higher", 60.0]),)

    def test_filter_state(self):
        self.assertEqual(hw4.parse_operation_line("filter-state:CA"),
                         ("filter-state", ["CA"]))

    def test_field_with_spaces_and_comma(self):
        self.assertEqual(hw4.parse_operation_line("percent:Ethnicities.White Alone, not Hispanic or Latino"), ("percent", ["Ethnicities.White Alone, not Hispanic or Latino"]),)

    def test_unknown_operation(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation_line("explode")

    def test_wrong_arg_count(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation_line("display:extra")

    def test_bad_number(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation_line(
                "filter-lt:Education.Bachelor's Degree or Higher:abc")

    def test_unsupported_field(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation_line("percent:Education.Not A Field")

    def test_field_without_category(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation_line("percent:Black Alone")

    def test_missing_state(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation_line("filter-state:")

    def test_missing_state_no_colon(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation_line("filter-state")


class TestIsSupportedField(unittest.TestCase):
    def test_education_field(self):
        self.assertTrue(hw4.is_supported_field("Education.High School or Higher"))

    def test_ethnicity_field_with_comma(self):
        self.assertTrue(hw4.is_supported_field("Ethnicities.White Alone, not Hispanic or Latino"))

    def test_wrong_case(self):
        self.assertFalse(hw4.is_supported_field("education.high school or higher"))

    def test_missing_category(self):
        self.assertFalse(hw4.is_supported_field("Black Alone"))


class TestGetPopulation(unittest.TestCase):
    def test_education_slo(self):
        slo = [reduced_data[2]]
        self.assertAlmostEqual(87911.145, hw4.get_population(slo, "Education.Bachelor's Degree or Higher"))

    def test_poverty_slo(self):
        slo = [reduced_data[2]]
        self.assertAlmostEqual(39908.869, hw4.get_population(slo, "Income.Persons Below Poverty Level"))

    def test_empty_list(self):
        self.assertEqual(0, hw4.get_population([], "Ethnicities.Black Alone"))


class TestGetPercent(unittest.TestCase):
    def test_one_county(self):
        slo = [reduced_data[2]]
        self.assertAlmostEqual(31.5, hw4.get_percent(slo, "Education.Bachelor's Degree or Higher"))

    def test_two_counties_poverty(self):
        two = [reduced_data[0], reduced_data[2]]   # Autauga and San Luis Obispo
        self.assertAlmostEqual(13.935644197, hw4.get_percent(two, "Income.Persons Below Poverty Level"))


class TestFilters(unittest.TestCase):
    def test_greater_is_strict(self):
        # San Luis Obispo is exactly 31.5, so only Yolo is greater
        result = hw4.filter_greater(
            reduced_data, "Education.Bachelor's Degree or Higher", 31.5)
        self.assertEqual(1, len(result))
        self.assertEqual("Yolo County", result[0].county)

    def test_greater_poverty_is_strict(self):
        # Yolo is exactly 19.1, so only Crawford is greater
        result = hw4.filter_greater(
            reduced_data, "Income.Persons Below Poverty Level", 19.1)
        self.assertEqual(1, len(result))
        self.assertEqual("Crawford County", result[0].county)

    def test_greater_ethnicity(self):
        # Autauga (18.7) and Pettis (3.4); Yolo is exactly 3.0
        result = hw4.filter_greater(reduced_data, "Ethnicities.Black Alone", 3.0)
        self.assertEqual(2, len(result))

    def test_less_is_strict_and_empty(self):
        # Crawford is exactly 14.3 and the lowest, so nothing is less
        result = hw4.filter_less(reduced_data, "Education.Bachelor's Degree or Higher", 14.3)
        self.assertEqual([], result)

    def test_less_ethnicity(self):
        # Crawford, Butte, Weston; San Luis Obispo is exactly 2.2
        result = hw4.filter_less(reduced_data, "Ethnicities.Black Alone", 2.2)
        self.assertEqual(3, len(result))

    def test_less_education(self):
        result = hw4.filter_less(
            reduced_data, "Education.Bachelor's Degree or Higher", 15.0)
        self.assertEqual(1, len(result))
        self.assertEqual("Crawford County", result[0].county)

    def test_filters_do_not_change_original(self):
        hw4.filter_greater(reduced_data, "Education.Bachelor's Degree or Higher", 30.0)
        self.assertEqual(7, len(reduced_data))


class TestCountyToString(unittest.TestCase):
    def test_has_name_and_state(self):
        text = hw4.county_to_string(reduced_data[2])
        self.assertIn("San Luis Obispo County", text)
        self.assertIn("CA", text)

    def test_has_demographic_information(self):
        text = hw4.county_to_string(reduced_data[2])
        self.assertIn("279083", text)
        self.assertIn("31.5", text)


class TestReadLines(unittest.TestCase):
    def test_missing_file(self):
        with self.assertRaises(OSError):
            hw4.read_lines("inputs/this_file_does_not_exist.ops")


class TestRunOperation(unittest.TestCase):
    def test_display_keeps_list(self):
        result = hw4.run_operation(("display", []), reduced_data)
        self.assertEqual(len(result), 7)

    def test_filter_state(self):
        result = hw4.run_operation(("filter-state", ["CA"]), reduced_data)
        self.assertEqual(len(result), 2)

    def test_filter_gt(self):
        result = hw4.run_operation(("filter-gt", ["Education.Bachelor's Degree or Higher", 30.0]), reduced_data)
        self.assertEqual(len(result), 2)

    def test_filter_lt(self):
        result = hw4.run_operation(("filter-lt", ["Education.Bachelor's Degree or Higher", 15.0]), reduced_data)
        self.assertEqual(len(result), 1)

    def test_filter_does_not_change_original(self):
        hw4.run_operation(("filter-state", ["CA"]), reduced_data)
        self.assertEqual(len(reduced_data), 7)

    def test_population_total_keeps_list(self):
        result = hw4.run_operation(("population-total", []), reduced_data)
        self.assertEqual(len(result), 7)

    def test_chained_filters(self):
        current = hw4.run_operation(("filter-state", ["CA"]), reduced_data)
        current = hw4.run_operation(("filter-gt", ["Education.Bachelor's Degree or Higher", 35.0]), current)
        self.assertEqual(1, len(current))
        self.assertEqual("Yolo County", current[0].county)

    def test_filter_with_no_matches(self):
        result = hw4.run_operation(("filter-state", ["ABC"]), reduced_data)
        self.assertEqual([], result)

    def test_operations_after_empty_result(self):
        empty = hw4.run_operation(("filter-state", ["ABC"]), reduced_data)
        empty = hw4.run_operation(("display", []), empty)
        empty = hw4.run_operation(("percent", ["Education.High School or Higher"]), empty)
        self.assertEqual([], empty)

if __name__ == "__main__":
    unittest.main()