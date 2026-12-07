Each result is the estimated percentage of the combined 2014 population of a selected group of counties that is below the poverty level. The filter in each file decides which counties are in the group, and the percentage describes only those counties.

- task2_a (21.10%): Among the 767 counties where the amount of people with a high school education or higher is below 80%, about 21.10% of the combined population is below the poverty level.
- task2_b (11.07%): Among the 124 counties where the amount of people with a bachelor's degree or higher is above 40%, about 11.07% of the combined population is below the poverty level.
- task2_c (19.80%): Among the 145 counties where the Hispanic or Latino portion of the population is above 40%, about 19.80% of the combined population is below the poverty level.
- task2_d (14.75%): Among the 2997 counties where the Hispanic or Latino portion of the population is below 40%, about 14.75% of the combined population is below the poverty level.

For each selected county, I multiplied its 2014 population by its poverty percentage divided by 100. Then I added those up, divided by the total 2014 population of the selected counties, and multiplied by 100. This is a population-weighted percentage, not an average of the county percentages, so larger counties count for more.

These results describe groups of counties, not individual people. For example, counties with a high Hispanic or Latino share have a poverty percentage of 19.80%, but that does not say whether the people below the poverty level in those counties are Hispanic or Latino. The results also cannot show cause, and counties that are selected by one trait differ in many other ways. The program only computes stats, it does not explain why they occur.

One limitation is the population estimate. The percentages are applied to the total 2014 population, but some of them, like education rates, probably describe only adults. Population and these percentages could change between years too, but to see that change you would have to upload data from every year. One piece of information that would help is data on an individual level, such as poverty status broken down by education level or ethnicity within each county.

If a selection has no population, for example if a filter matches no counties, the percentage is undefined. This prints an error instead of reporting a value of 0. None of the four selections above were empty.