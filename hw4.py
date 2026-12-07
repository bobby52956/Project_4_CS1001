import sys
import build_data
import hw3
from data import CountyDemographics


# Purpose: check whether a field name is one the program supports
# Input: field (str) - e.g. "Education.Bachelor's Degree or Higher"
# Output:  True if the field is supported, otherwise False
def is_supported_field(field: str) -> bool:
    fields = [
        "Education.Bachelor's Degree or Higher",
        "Education.High School or Higher",
        "Ethnicities.American Indian and Alaska Native Alone",
        "Ethnicities.Asian Alone",
        "Ethnicities.Black Alone",
        "Ethnicities.Hispanic or Latino",
        "Ethnicities.Native Hawaiian and Other Pacific Islander Alone",
        "Ethnicities.Two or More Races",
        "Ethnicities.White Alone",
        "Ethnicities.White Alone, not Hispanic or Latino",
        "Income.Persons Below Poverty Level",
    ]
    return field in fields


# Purpose: parse and check one nonblank line of the operations file
# Input:   line (str) - e.g. "filter-gt:Education.Bachelor's Degree or Higher:60"
# Output:  a tuple of the operation name and a list of its arguments (the number in filter-gt and filter-lt is converted to a float)
# Raises:  ValueError with a message if the line is not valid
def parse_operation_line(line: str) -> tuple[str, list]:
    parts = []
    for piece in line.strip().split(":"):
        parts.append(piece.strip())

    name = parts[0]
    args = parts[1:]

    if name == "display" or name == "population-total":
        if len(args) != 0:
            raise ValueError(f"'{name}' expects 0 arguments, got {len(args)}")

    elif name == "filter-state":
        if len(args) == 0 or args[0] == "":
            raise ValueError("missing state abbreviation")
        if len(args) != 1:
            raise ValueError(f"'{name}' expects 1 argument, got {len(args)}")

    elif name == "population" or name == "percent":
        if len(args) != 1:
            raise ValueError(f"'{name}' expects 1 argument, got {len(args)}")
        if not is_supported_field(args[0]):
            raise ValueError(f"unsupported field '{args[0]}'")

    elif name == "filter-gt" or name == "filter-lt":
        if len(args) != 2:
            raise ValueError(f"'{name}' expects 2 arguments, got {len(args)}")
        if not is_supported_field(args[0]):
            raise ValueError(f"unsupported field '{args[0]}'")
        try:
            args[1] = float(args[1])
        except ValueError:
            raise ValueError(f"invalid numeric argument '{args[1]}'")

    else:
        raise ValueError(f"unknown operation '{name}'")

    return (name, args)


# Purpose: read all the lines of the operations file
# Input: path (str) - the path to the operations file
# Output:  a list of the lines in the file
# Raises:  OSError if the file cannot be opened
def read_lines(path: str) -> list[str]:
    with open(path) as file:
        return file.readlines()


# Purpose: estimate the 2014 population in a field's category
# Input:  counties (list of CountyDemographics); field (str) - a supported field such as "Ethnicities.Black Alone"
# Output:  the estimated subpopulation as a float
def get_population(counties: list[CountyDemographics], field: str) -> float:
    category, key = field.split(".", 1)
    if category == "Education":
        return hw3.population_by_education(counties, key)
    elif category == "Ethnicities":
        return hw3.population_by_ethnicity(counties, key)
    else:
        return hw3.population_below_poverty_level(counties)


# Purpose: find the population-weighted percentage for a field
# Input:  counties (list of CountyDemographics); field (str) - a supported field
# Output:  the percentage as a float
def get_percent(counties: list[CountyDemographics], field: str) -> float:
    category, key = field.split(".", 1)
    if category == "Education":
        return hw3.percent_by_education(counties, key)
    elif category == "Ethnicities":
        return hw3.percent_by_ethnicity(counties, key)
    else:
        return hw3.percent_below_poverty_level(counties)


# Purpose: keep counties whose field value is greater than a number
# Input:  counties (list of CountyDemographics); field (str); number (float)
# Output:  a new list of the counties that pass
def filter_greater(counties: list[CountyDemographics], field: str, number: float) -> list[CountyDemographics]:
    category, key = field.split(".", 1)
    if category == "Education":
        return hw3.education_greater_than(counties, key, number)
    elif category == "Ethnicities":
        return hw3.ethnicity_greater_than(counties, key, number)
    else:
        return hw3.below_poverty_level_greater_than(counties, number)


# Purpose: keep counties whose field value is less than a number
# Input:  counties (list of CountyDemographics); field (str); number (float)
# Output:  a new list of the counties that pass
def filter_less(counties: list[CountyDemographics], field: str, number: float) -> list[CountyDemographics]:
    category, key = field.split(".", 1)
    if category == "Education":
        return hw3.education_less_than(counties, key, number)
    elif category == "Ethnicities":
        return hw3.ethnicity_less_than(counties, key, number)
    else:
        return hw3.below_poverty_level_less_than(counties, number)


# Purpose: turn one county into readable text for the display operation
# Input:  county (CountyDemographics)
# Output:  a string with the county name, state, and demographic information
def county_to_string(county: CountyDemographics) -> str:
    text = f"{county.county}, {county.state}\n"
    text += f"  Age: {county.age}\n"
    text += f"  Education: {county.education}\n"
    text += f"  Ethnicities: {county.ethnicities}\n"
    text += f"  Income: {county.income}\n"
    text += f"  Population: {county.population}\n"
    return text


# Purpose: run one operation and print its output
# Input:  operation (tuple) - the name and argument list from parse_operation_line; counties (list) - the current list
# Output:  the current list after the operation. Filters give back a new list; every other operation gives back the same list unchanged.
def run_operation(operation: tuple[str, list], counties: list[CountyDemographics]) -> list[CountyDemographics]:
    name = operation[0]
    args = operation[1]
    result = counties

    if name == "display":
        for county in counties:
            print(county_to_string(county))

    elif name == "filter-state":
        result = hw3.filter_by_state(counties, args[0])
        print(f"Filter: state == {args[0]} ({len(result)} entries)")

    elif name == "filter-gt":
        result = filter_greater(counties, args[0], args[1])
        print(f"Filter: {args[0]} gt {args[1]} ({len(result)} entries)")

    elif name == "filter-lt":
        result = filter_less(counties, args[0], args[1])
        print(f"Filter: {args[0]} lt {args[1]} ({len(result)} entries)")

    elif name == "population-total":
        print(f"2014 population: {hw3.population_total(counties)}")

    elif name == "population":
        print(f"2014 {args[0]} population: {get_population(counties, args[0])}")

    elif name == "percent":
        if hw3.population_total(counties) == 0:
            print(f"Error: cannot compute percentage for {args[0]}, "
                  "the total population is 0")
        else:
            print(f"2014 {args[0]} percentage: {get_percent(counties, args[0])}")

    return result


# Purpose: run the operations processor. Read the operations file named on the command line, load the county data, then carry out each operation in order, printing the results.
# Input:   none directly; the operations file path comes from sys.argv
# Output:  None
def main() -> None:
    # sys.argv is the list of words typed on the command line
    # A correct run has exactly 2 items: the program name and the file
    if len(sys.argv) != 2:
        print("Usage: python hw4.py <operations_file>")
        return  # stop main early, nothing else should run

    # Try to read the file. If it is missing or can't be opened, raise an OSError, and print a message and stop instead of crashing.
    try:
        lines = read_lines(sys.argv[1])  # sys.argv[1] is the file's path
    except OSError as error:
        print(f"Error: cannot open '{sys.argv[1]}': {error}")
        return

    # Load all of the counties and print how many there are.
    all_counties = build_data.get_data()
    print(f"Loaded {len(all_counties)} entries")

    # "current" is the list the operations work on. It starts as every county.
    # Each filter gives back a smaller new list that replaces it
    current = all_counties

    # Go through the file one line at a time. line_number goes up for EVERY line, including blank ones
    line_number = 0
    for line in lines:
        line_number += 1

        # Blank lines are ignored.
        if line.strip() == "":
            continue  # skip to the next line

        # Turn the line into an operation. A bad line raises a ValueError,
        try:
            operation = parse_operation_line(line)
        except ValueError as error:
            print(f"Error on line {line_number}: {error}")
            continue

        # Run the operation. Filters return a new list
        current = run_operation(operation, current)


if __name__ == "__main__":
    main()

