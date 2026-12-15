# Analysis of NOAA Storm Data from 2016 to 2020
## STAT 3205 Final Project
### Author: Sadie Bucco                                          
### Date: 12//17/26

\

## Executive Summary 

### AI Declaration
I declare that no generative AI tools were used in any part of this project, 
including the code, the analysis, and the report.\
\
Signed: Sadie Bucco

### Abstract

NOAA's Storm Events Database records severe weather events across the United 
States, collecting large amounts of publicly available data. The 2016-2020 
window includes multiple severe hurricane seasons, including 2017 (Hurricanes 
Harvey, Irma, and Maria), which resulted in extremely damages and one 
of the costliest seasons on record. This project analyzes this time window 
and asks (1) if the location recorded for each fatality is associated with the 
event type that caused it, (2) how in-water deaths caused by rip currents 
distribute across age groups, and (3) whether crop damage costs caused by hurricanes 
align with the increased overall damage costs from the 2017 hurricane season. To 
answer these questions, a reproducible pipeline is built that combines 
data from the event details and fatalities files form the years 2016-2020 into a 
single, four-table SQLite database connected through foreign keys. Before being 
loaded into the database, missing values were handled appropriately and damage 
costs and datetimes were converted. The final database was validated with five 
assertion checks. Finally, the three research questions were answered with a 
combination of SQL queries and Python graphs.

### Main Results

The main results from this analysis suggest that (1) fatality location appears to 
differ by event type, (2) in-water deaths caused by rip currents are higher 
in the age group 15-19, and (3) crop damage patterns did not match the expected 
rise in 2017. Visualizing fatality locations per event type showed that certain 
events do in fact have higher amounts of fatalities for specific locations. 
These patterns are consistent what would be expected from how each type of event 
causes harm, such as floods increasing the number of drownings. The analysis 
covers only the top 10 deadliest events. Looking specifically at in-water deaths 
caused by rip currents, results showed that the most deaths occurred in ages 15-19, 
with the largest share of 17% of deaths occurring in this age group. Finally, an 
analysis of crop damage costs between years showed that 2018 had the highest total 
crop damage caused by hurricanes at 4.4 billion. Further analysis suggests that 
this was a result of two major hurricanes in 2018 that had a larger impact on 
agricultural and farm land.

These results are limited in that they only represent events that were observed 
and recorded in the NOAA database, damages values are estimates and many damage 
values are missing, the analysis covers only the 5 year span between 2016 and 
2020, and the findings can only show association, not direct causation.

\
\
\
\
\
\

## Project and Data Overview

This project uses NOAA's Storm Events Database, with records from 2016 through 2020. 
The database documents storms and other significant weather events across 
the United States. Each record includes the event type, start and end times, 
location, injuries, fatalities, damage estimates, and a narrative description. 
For each year, NOAA publishes three files: event details, locations, and 
fatalities. I used the details and fatalities files for each year to answer 
my research questions. I excluded the locations files because they did not 
provide information relevant to my questions and had substantial missingness. 
The data was downloaded directly from the Storm Events Database website 
[^1]. After being loaded and cleaned, it was uploaded to a SQLite 
database [storm_data.db](/scripts/storm_data.db).

### Decision for Years 2016-2020

I chose 2016 through 2020 because this period includes several of the most 
destructive hurricane seasons in recent years. In particular, 2017 included 
Hurricanes Harvey, Irma, and Maria, which affected different regions of the 
United States and caused billions of dollars in damage [^2]. The period 
also includes Hurricanes Florence and Michael in 2018 and the record-setting 
2020 season. These years provide a useful window for examining damage costs and 
fatalities. However, since the storm damage in this database is recorded by 
event type and location rather than by named storm, my results reflect 
collecitve damage rather than the total cost of any individual hurricane.

## Entity Relationship Diagram (ERD)

<img src="erd/erd.png" alt="Entity Relationship Diagram" width="600"/>

### ERD Decisions

In the raw details table, each row represents a single event with an event_id.
Since multiple events can be connected to one episode and multiple events can
occur in the same state, episode-level and state-level attributes repeat across
multiple rows. To normalize the schema and avoid redundancy in the data, I
separated those attributed into their own dedicated tables and linked them to 
events through foregin keys.

First, I moved episode-level columns to their own 'episodes' table. Because
multiple events can belong to one episode, storing episode_id in its own table
lets each episode only appear once. Additionally, since each episode has an
associated narrative, episode_narrative can be stored alongside episode_id in
this table to avoid repetition. The events table can then reference 'episodes'
through episode_id as a foreign key.

Next, I moved state-level columns to their own 'states' lookup table. Since
multiple events can occur within the same state, storing state and state_fips
once per unique state avoids repeating state names across event rows. The events
table can then reference 'states' through state_fips as a foreign key.

Finally, columns with information specific to an individual event, such as
event_type, event_narrative, begin_date_time, end_date_time, etc. were not moved
to other tables because they can vary for each event.

## Data Cleaning Decisions

After downloading the necessary files, I cleaned the data, starting with the 
DAMAGE_PROPERTY and DAMAGE_CROPS columns. In the NOAA database, cost estimates 
are stored as text, with the number abbreviated using "K", "M", or "B" for 
thousands, millions, and billions. To make these values usable in calculations, 
I converted them to numeric floats. These columns also contained many missing 
values. I kept them as missing (NA) rather than converting them to zero. A zero 
is a valid report of no damage, so converting missing values to zero would 
assume that every unknown value meant no damage. Conversely, converting all 
zeros to missing would discard real reports of no damage. Missing values were 
already encoded uniformly in the raw data as blank cell, so no recoding was needed.

Next, I converted all date and time values to pandas datetime objects, parsing 
them with the format %d-%b-%y %H:%M:%S. This included BEGIN_DATE_TIME and 
END_DATE_TIME from the details files and FATALITY_DATE from the fatalities files. 
I then stored them as strings in the format %Y-%m-%d %H:%M:%S, which sorts 
correctly as text and can be loaded into the SQLite database. Because events 
occurred across different parts of the country, the time zone is recorded in 
CZ_TIMEZONE. However, this column is not uniform, mixing formats such as EST-5 
and GST10. To standardize this, I added a column, timezone_offset, giving the 
difference in hours between the recorded time zone and Coordinated Universal 
Time (UTC), stored as a float so it can be used in calculations. The date and 
time columns remain in local time, and the offset allows them to be converted to 
UTC when needed.

Finally, the STATE column contains both states and non-state regions, including 
US territories and large bodies of water (for example, Gulf of Mexico). To 
handle this, I added a column, region_type, labeling each location as a state, 
territory, or body of water. This keeps the labels more precise than treating 
every entry as a state. NOAA already provides a unique state_fips code for each 
region, including territories and bodies of water. I did not remove the non-state 
events, because they still carry useful information and can be separated from 
states using region_type. The District of Columbia was kept as its own entry and 
labeled as a state.

The data contain additional missing values, but none that warrant excluding rows. 
Fields such as magnitude, flood cause, and category have high missingness. Much 
of this is expected, since these fields apply only to certain event types, so I 
did not treat it as a reason to exclude records. Some missingness in fields like 
magnitude may also reflect unrecorded values rather than inapplicability, however 
these fields were not used in my analysis. The fields needed throughout the 
analysis, including EVENT_TYPE, dates, and STATE, are complete, so no rows were 
dropped at this stage. Missing values in damage and age were handled within the 
specific questions that used them.

When loading the data into the SQLite database, the fatalities table raised a 
foreign key error. Four event_id values in the fatalities data did not appear in 
the details data. Upon inspection, these fatalities occurred in early 2016 
(January and March). They were likely attributed to events that occurred in 2015, 
which were outside the years included in my analysis. Because these rows could 
not be linked to an event type or location, I dropped them, removing four fatality 
records. All column names were standardized to lowercase before being loaded into 
the SQLite database.

## Research Questions

### Question 1

Using the created database, I posed three research questions to better understand
the data. The first question I asked was where people were when they died and
whether that location was associated with the type of event that caused the
fatality. In asking this question, I aimed to gain a deeper understanding of how
different events affect fatalities in specific locations.

To get the data I needed, I wrote a query that counted the number of fatalities
for each combination of event type and fatality location. I then chose the top
10 event types with the highest total number of fatalities to analyze. This made
the graph easier to interpret than if I had included all 48 event types, while
still providing enough information to answer the question. For this purpose,
fatalities with unknown locations were kept for the analysis. These locations 
were specifically listed as "unknown", however it does slightly limit this 
analysis as that information could be useful. I then created a stacked bar chart 
showing each event type and its total number of fatalities, with each bar colored 
by the proportion of deaths at each location (Figure 1).

<img src="output/plot_1.png" alt="Fatalities by event type and location" width="800"/>

*Figure 1: Fatalities by Event Type and Location, 2016-2020* [^5]

These results suggest that death location differs clearly by event type. Most
event types included a range of fatality locations, however some showed more
specific patterns. For event types related to temperature, such as cold/wind
chill, excessive heat, and heat, a large share of fatalities occurred outside.
For event types related to water, such as flash floods and floods, a large
proportion of fatalities occurred in water. For rip currents, almost all
fatalities occurred in water. Additionally, the majority of tornado related
fatalities occurred in homes, with a relatively larger share of mobile/trailer
home deaths. Conceptually, these associations make sense. Temperature related
deaths such as heat stroke are likely to happen during outdoor activities,
flooding is likely to cause drownings, and tornado winds are likely to cause
damage to houses.

From these findings, I concluded that for the event types that I looked at, death
location appears to be related to event type. Additionally, the patterns match
what we would expect from how each type of event causes harm. This analysis only
covers the top 10 event types by total fatalities, so it may not hold for less
deadly event types.

### Question 2

As a follow-up to my first question, I wanted to analyze fatalities from a
specific event type. Since almost all deaths from rip currents occurred in water,
I wanted to explore how the number of deaths differed across ages for people who
drowned in rip currents. Since rip currents are known for their strength, I
hypothesized that both young children and older adults would account for more of
the deaths.

To obtain the data I needed, I wrote a second query that extracted all fatalities
that occurred in water and were caused by rip currents. 301 fatalities met these
criteria, and 21 were left out because no age was recorded, resulting in a total 
of 280. I then created a histogram to visualize the distribution of these 
fatalities across ages (Figure 2). All ages reported for these events were 
between 5 and 78, spanning a large range of ages for my analysis. I split the 
histogram into 15 bins, where each bin represented a range of roughly five years. 

<img src="output/plot_2.png" alt="Age distribution of in-water rip current fatalities" width="600"/>

*Figure 2: Distribution of Age for In-Water Rip Current Fatalities*

The distribution has a slight right skew, with more deaths at younger ages. The
largest number of deaths occurred at ages roughly 15-20, with 48 of the 280
deaths recorded in just that group (Table 1).

| age_group   |   count |   mean |
|:------------|--------:|-------:|
| 5 - 9       |       4 |      6 |
| 10 - 14     |      22 |     13 |
| 15 - 19     |      48 |     17 |
| 20 - 24     |      26 |     22 |
| 25 - 29     |      26 |     27 |
| 30 - 34     |      20 |     32 |
| 35 - 39     |      18 |     37 |
| 40 - 44     |      13 |     42 |
| 45 - 49     |      23 |     47 |
| 50 - 55     |      21 |     52 |
| 55 - 59     |      15 |     57 |
| 60 - 64     |      17 |     61 |
| 65 - 69     |      10 |     67 |
| 70 - 74     |      11 |     72 |
| 75 - 79     |       6 |     76 |

*Table 1: Death Count and Mean Age for Each Age Group*

This was not what I expected from my hypothesis. Deaths at the youngest ages and 
at older ages were not more common, and instead in-water deaths from rip currents 
were most common among teens and young adults. These are counts of deaths and not 
rates, so they don't show which age group is at greatest risk. Teens and young 
adults may account for more deaths partly because they make up a large share of 
the people swimming at beaches. With the data available, I can only confirm 
overall counts, not the frequency of deaths for each age group.

### Question 3

As a third research question, I explored which event type had the highest overall
cost in crop damage, and how that cost was distributed across years. Knowing that
many major hurricanes occurred in 2017, most notably hurricane Harvey, Irma, and 
Maria, I hypothesized that hurricanes would cause the most overall damage in 2017. 
However, these hurricanes hit places such as Florida and Texas, so I wasn't sure 
how much they affected farmland and crops in comparison to other storms. 

To gather the necessary data, I ran a third query to find the event types with
the highest total crop damage, and a fourth query to separate the damage for the
top event type across years. The first query showed that the event type that
caused the most crop damage across all five years was Hurricanes/Typhoons, with
a total of roughly 4.9 billion dollars (Table 2). Missing damage values were
left as missing, so these totals only include events with a recorded estimate.

| Event Type          | Damage Cost   | USD        |
|:--------------------|--------------:| ----------:|
| Hurricane (Typhoon) | 4.89925e+09   | 4.9 B      |
| Flood               | 1.86111e+09   | 1.86 B     |
| Cold/Wind Chill     | 7.5e+08       | 750 M      |
| Tropical Storm      | 4.0337e+08    | 403.37 M   |
| Frost/Freeze        | 3.85719e+08   | 385.72 M   |

*Table 2: Total Crop Damage By Event Type, 2016-2020*

Using the second query, I created a bar chart of the crop damage for this event
type per year from 2016 to 2020 (Figure 3). This plot showed that 2018 held the
majority of the damage, with about 4.4 billion dollars.

<img src="output/plot_3.png" alt="Crop damage from hurricane events by year" width="700"/>

*Figure 3: Crop Damage Costs for Hurricane Events From 2016-2020*

These results were different from my hypothesis, where I expected to see large
amounts of crop damage in 2017. After looking into the individual events, I realized
that there were also some major hurricanes in 2018, notably hurricane Michael 
and hurricane Florence, that affected areas with more farmland causing billions 
of dollars in agricultural damage [^3][^4]. Upon further inspection, nearly all 
of the 2018 hurricane crop damage was concentrated in two episode IDs (Table 3), 
totaling almost the entire 4.4 billion. The damage was also concentrated in two
states, Georgia and Florida, whose combined damage matched that of the two 
episodes (Table 4). This suggests that each of the two episodes identified 
correspond to one of the two states.

|   episode_id |   damage_crops | USD      |
|-------------:|---------------:|---------:|
|       130186 |      2.888e+09 | 2.9 B    |
|       130185 |      1.5e+09   | 1.5 B    |
|       136010 |      6.25e+06  | 6.25 M   |
|       143414 |      2e+06     | 2 M      |
|       129101 |      0         | 0        |

*Table 3: Crop Damage Costs by Episode ID*

| state   |   damage_crops | USD      |
|:--------|---------------:| --------:|
| GEORGIA |      2.888e+09 | 2.9 B    |
| FLORIDA |      1.5e+09   | 1.5 B    |
| GUAM    |      8.25e+06  | 8.25 M   |
| ALABAMA |      0         | 0        |
| HAWAII  |      0         | 0        |

*Table 4: Crop Damage Costs by State*

Because Hurricane Michael caused substantial agricultural damage in both Georgia 
and Florida and individual storms can have multiple episode IDs, these results 
suggest that the 2018 crop damage is in fact largely attributed to Hurricane 
Michael. However, because the NOAA Storm Database does not record specific storm 
names or episode start dates, this is an assumption based on the data 
rather than a confirmed finding.

## Limitations and Ethics

A major limitation of this data is that events are only recorded if they are 
observed and reported. Events that occur in more rural areas may not be observed 
and therefore can go unreported. This can result in more populated areas having 
more reports simply because they have more people, not necessarily because more 
events are occuring in those areas. In addition to reporting bias, many numerical 
values in the data, such as damage costs, are rough estimates rather than preicse 
amounts. Further, they are not adjusted for inflation, which can make more recent 
years appear to have higher damage costs. Since this data goes back to the 1950's, 
reported costs are not directly comparable between far apart years and would 
require user adjustment to be fairly compared. Finally, this data contains many 
missing or ambiguous values that need to be carefully separated or dropped from 
the analysis. For example, property and crop damage values reported as zero could 
mean either that no damage occurred or that damage was unknown. In this analysis, 
I assumed that zeros were true reports of no damage, retaining them as 0 while 
leaving missing values as NA. In reality, some zeros may be placeholders for 
unknown damage. As a result, damage totals are likely understated, and results 
should be interpreted as describing reported damage rather than actual damage.

In addition to these limitations, there are important ethical concerns to be 
noted when using this data. Fatality records include real people's ages, sexes, 
locations, and dates of death. Although names and other direct identifiers are 
not included, these fields combined can make an individual identifiable. 
Therefore, this information needs to be treated with caution and respect for the 
individual and their family. In this analysis, fatalities were not reported 
individually, but rather in large groups to assess overall counts. 

[^1]: NOAA National Center for Environmental Information Storm Events Database, (https://www.ncei.noaa.gov/access/storm-events-database/) 

[^2]: Americares, Hurricanes 2017 Rebuilding Lives Restoring Health, (https://www.americares.org/emergency-program/ep-hurricanes2017/)

[^3]: Daniels, J, Agricultural damage from Hurricane Michael forecast to top $1.3 billion, led by cotton and pecans, CNBC, 2018, (https://www.cnbc.com/2018/10/15/agricultural-damage-from-hurricane-michael-forecast-to-top-1point3-billion.html)

[^4]: Hurricane Florence Recovery Recommendations, North Carolina State Government, 2018, (https://www.osbm.nc.gov/documents/files/florence-report-full-rev20181016v10/open) 

[^5]: Python Charts, Plotly Colors: Discrete Palettes, Color Maps, and Continuous Scales, 2026, (https://www.pythoncharts.com/plotly/plotly-colors/)