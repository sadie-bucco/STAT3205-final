## Project and Data Overview


## Decision for Years 2016-2020

Contains the year 2017 which had the longest streak of consecutive
hurricanes since 1966 and contained multiple major hurricanes including Harvey,
Irma, and Maria, which resulted in billions of dollars of collective damage.

## Entity Relationship Diagram (ERD)

![Entity Relationship Diagram](../erd/erd.png)

## ERD Decisions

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

Kept missing values in damage_property and damage_crops as NA rather than 
converting to zero. Zero damage is a valid report, so converting missing values 
to 0 would assume all unkown values have no damage which is not necessarily
true, it just means it was unreported. All missing values were already
standardized and reported as nan.

Date and time values were converted to pandas datetime values with the format 
%d-%b-%y %H:%M:%S. Once standardized to this format, they were restored as 
strings in the format %Y-%m-%d %H:%M:%S.

An additional column labeled timezone_offset was added which described the 
hourly difference between the times in the recorded timezone vs UTC.

'State' contains non-state regions including US territories and large bodies of 
water. To handle this, an additional column labeled 'region_type' was added to 
the data to define if the region is a state, territory, or body of water. This 
keeps the labels more precise, separating states and non states rather than 
just labeling everything as state. Additionally, in NOAA data, each region has 
a specific state_fips, including terittories and bodies of water. Non-state 
events are not removed from the data as they still carry useful information and 
can be distinguished from states with a flag. District of Columbia kept as 
separate state.

There are additional missing values across the data, but none that warrant 
exclusion. Features such as magnitude, flood cause, and category have high 
missingness. However, this is to be expected since these are event specific 
features that can only be recorded for certain events. All necessary information 
to conduct the analysis is non missing, so no rows need to be dropped from the 
data.

When loading the data into the sql database, fatalities raised an error. Four 
event_id's in fatalities were not in details. Upon further inspection, these 
fatalities were in earlier months of the year 2016 including january and march. 
These deaths were likely attributed to events that occured in 2015 which I did 
not include in my analysis. Therefore, I dropped these four rows.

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

![Figure 1: Fatalities by Event Type and Location, 2016-2020](../output/plot_1.png)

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

![Figure 2: Distribution of Age for In-Water Rip Current Fatalities](../output/plot_2.png)

The distribution has a slight right skew, with more deaths at younger ages. The
largest number of deaths occurred at ages roughly 15-20, with 48
deaths recorded in just that group (Table 1).

**Table 1: Death Count and Mean Age for Each Age Group**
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

**Table 2: Total Crop Damage By Event Type, 2016-2020**
| Event Type          | Damage Cost |
|:--------------------|------------:|
| Hurricane (Typhoon) | 4.89925e+09 |
| Flood               | 1.86111e+09 |
| Cold/Wind Chill     | 7.5e+08     |
| Tropical Storm      | 4.0337e+08  |
| Frost/Freeze        | 3.85719e+08 |

Using the second query, I created a bar chart of the crop damage for this event
type per year from 2016 to 2020 (Figure 3). This plot showed that 2018 held the
majority of the damage, about 4.4 billion dollars.

![Figure 3: Crop Damage Costs for Hurricane Events From 2016-2020](../output/plot_3.png)

These results were different from my hypothesis, where I expected to see large
amounts of damage in 2017. After looking into the individual events, I realized
that there were also some major hurricanes in 2018, notably hurricane Michael 
and hurricane Florence, that affected areas with more farmland. 

## Limitations and Ethics