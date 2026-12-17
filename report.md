# Analysis of NOAA Storm Data from 2016 to 2020
## STAT 3205 Final Project
### Author: Sadie Bucco                                          
### Date: 12/17/26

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
separated those attributes into their own dedicated tables and linked them to 
events through foreign keys.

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

I also moved fatality records into a separate 'fatalities' table linked to 
'events' through event_id. Because a single event can have multiple, one, 
or even no fatalities, storing them in a separate table preserves the one to 
many relationship and prevents duplicating event details.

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

\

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

\
\
\
\
\
\

| age_group   |   count |   mean age |
|:------------|--------:|-----------:|
| 5 - 9       |       4 |          6 |
| 10 - 14     |      22 |         13 |
| 15 - 19     |      48 |         17 |
| 20 - 24     |      26 |         22 |
| 25 - 29     |      26 |         27 |
| 30 - 34     |      20 |         32 |
| 35 - 39     |      18 |         37 |
| 40 - 44     |      13 |         42 |
| 45 - 49     |      23 |         47 |
| 50 - 55     |      21 |         52 |
| 55 - 59     |      15 |         57 |
| 60 - 64     |      17 |         61 |
| 65 - 69     |      10 |         67 |
| 70 - 74     |      11 |         72 |
| 75 - 79     |       6 |         76 |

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

\
\
\
\
\
\
\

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

[^1]: NOAA National Center for Environmental Information Storm Events Database, 
(https://www.ncei.noaa.gov/access/storm-events-database/) 

[^2]: Americares, Hurricanes 2017 Rebuilding Lives Restoring Health, 
(https://www.americares.org/emergency-program/ep-hurricanes2017/)

[^3]: Daniels, J, Agricultural damage from Hurricane Michael forecast to top 
$1.3 billion, led by cotton and pecans, CNBC, 2018, 
(https://www.cnbc.com/2018/10/15/agricultural-damage-from-hurricane-michael-forecast-to-top-1point3-billion.html)

[^4]: Hurricane Florence Recovery Recommendations, North Carolina State Government, 
2018, (https://www.osbm.nc.gov/documents/files/florence-report-full-rev20181016v10/open) 

[^5]: Python Charts, Plotly Colors: Discrete Palettes, Color Maps, and Continuous 
Scales, 2026, (https://www.pythoncharts.com/plotly/plotly-colors/)

\
\

## Appendix 

**Downloading Data From NOAA Storm Events Database**\
Download event details and fatalities files for 2016-2020.

```bash
# make data directory
mkdir -p ../data

# make output directory for later use
mkdir -p ../output

# link website using curl 
data_site="https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/"
curl "$data_site" > files.html

# find files for chosen years by name
files=$
(grep -oE "StormEvents_(details|fatalities)-ftp_v1\.0_d(201[6-9]|2020)_c[0-9]{8}\.csv\.gz" files.html 
| sort | uniq)

# extract most recent version to use for all files (last version listed)
version=$(echo "$files" | tail -1 | grep -oE "[0-9]{8}")

# use only files with the selected version
selected=$(echo "$files" | grep _c"$version")

# for loop to download files for selected years 
for name in $selected
do
    curl "$data_site$name" > "../data/$name"
    echo "$name" >> "../data/download_log.txt"
done
```

**Constructing Database Outline**\
Set up schema.sql file for the structure of the database.

```sql
-- turn foreign keys on
PRAGMA foreign_keys = ON;

-- create table for episodes
CREATE TABLE episodes (
    episode_id INTEGER NOT NULL PRIMARY KEY,
    episode_narrative TEXT
);

-- create table for states
CREATE TABLE states (
    state_fips INTEGER NOT NULL PRIMARY KEY,
    state TEXT,
    region_type TEXT
);

-- create table for events, linked to states and episodes
CREATE TABLE events (
    event_id INTEGER NOT NULL PRIMARY KEY,
    episode_id INTEGER NOT NULL REFERENCES episodes(episode_id),
    event_type TEXT NOT NULL,
    event_narrative TEXT,
    damage_property FLOAT,
    damage_crops FLOAT,
    tor_f_scale TEXT,
    flood_cause TEXT,
    begin_date_time TEXT NOT NULL,
    end_date_time TEXT NOT NULL,
    cz_timezone_offset FLOAT,
    state_fips INTEGER REFERENCES states(state_fips)
);

-- create table for fatalities, linked to events by event_id
CREATE TABLE fatalities (
    fatality_id INTEGER NOT NULL PRIMARY KEY,
    event_id INTEGER NOT NULL references events(event_id),
    fatality_type TEXT,
    fatality_date TEXT,
    fatality_age INTEGER,
    fatality_sex TEXT,
    fatality_location TEXT
);
```

**Cleaning Data and Loading into SQLite Database**\
Convert damage values to numerical, assess missing values, convert datetimes into 
storable formats, separate region types, and standardize column names. Load 
selected columns into database and run five assertions to check the data. 

```python
import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path

# SQL Database

# initialize database
con = sqlite3.connect("storm_data.db")
cur = con.cursor()

# open schema.sql file and read it into sql_script
with open("schema.sql", "r") as file:
    script_sql = file.read()
    
# pass script_sql into cur.executescript()
con.execute("PRAGMA foreign_keys = ON")
cur.executescript(script_sql)

# check correct setup
cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
print(cur.fetchall())

# commit changes
con.commit()

# Load Data

# define function to load each file by type of data stored
def load_file(data_type):

    # find files with right data type
    with open("../data/download_log.txt", "r") as file:
        file_names = [line.strip() for line in file if data_type in line]

    # read data in each selected file 
    data = [pd.read_csv("../data/" + f) for f in file_names]

    # use pd.concat to combine data into one DataFrame
    return pd.concat(data, ignore_index=True)

# call function for details and fatalities data
details_df = load_file("details")
fatalities_df = load_file("fatalities")

# check data
print(details_df.shape)
print(fatalities_df.shape)

# Clean Data

# clean DAMAGE_PROPERTY and DAMAGE_CROPS 

# define function to map letters to associated multiplication value
def multiplier(letter):
    if letter == "K":
        return 1000 # K = one thousand
    elif letter == "M":
        return 1000000 # M = one million
    elif letter == "B":
        return 1000000000 # B = one billion
    else:
        return 1 # no letter = no multiplication needed

# def function to apply multipliers to values 
def new_values(column):
    split = column.str.extract(r'^(?P<number>[\d.]+)(?P<letter>[KMB]?)$')
    multiply = [multiplier(l) for l in split["letter"]]
    
    return split["number"].astype(float)*multiply

details_df["damage_property"] = new_values(details_df["DAMAGE_PROPERTY"])
details_df["damage_crops"] = new_values(details_df["DAMAGE_CROPS"])

# assess missingness
print(details_df["damage_property"].isnull().sum()) # 60675
print(details_df["damage_crops"].isnull().sum()) # 59295

# check true zeros 
print((details_df["damage_property"] == 0).sum()) # 180800
print((details_df["damage_crops"] == 0).sum()) # 242037

# keep missing values as NA (check that all missing values have same nan code)
print(details_df["damage_property"].unique())
print(details_df["damage_crops"].unique())

# clean BEGIN_DATE_TIME and END_DATE_TIME 

# convert to datetime format 
details_df["begin_date_time"] = pd.to_datetime(details_df["BEGIN_DATE_TIME"],  
format="%d-%b-%y %H:%M:%S")
details_df["end_date_time"] = pd.to_datetime(details_df["END_DATE_TIME"],  
format="%d-%b-%y %H:%M:%S")

# convert back to string
details_df["begin_date_time"] = details_df["begin_date_time"]
.dt.strftime("%Y-%m-%d %H:%M:%S")
details_df["end_date_time"] = details_df["end_date_time"]
.dt.strftime("%Y-%m-%d %H:%M:%S")

# check that it worked correctly 
print(details_df["begin_date_time"].head(3))

# clean CZ_TIMEZONE 

# check value types
print(details_df["CZ_TIMEZONE"].value_counts())

# extract time zone and offset using regex 
timezone_split = details_df["CZ_TIMEZONE"]
.str.extract(r'^[A-Z]{3,4}(?P<offset>[+-]?\d+)$')

# create new column with timezone offset stored as floats
details_df["cz_timezone_offset"] = timezone_split["offset"].astype(float)

# clean STATE 

# check value types and counts
print(details_df["STATE_FIPS"].value_counts())
print(details_df["STATE"].value_counts())

# standardize all names to uppercase
details_df["STATE"] = details_df["STATE"].str.strip().str.upper()

# define which categories are territories or bodies of water
territory = ['PUERTO RICO', 'AMERICAN SAMOA', 'GUAM', 'VIRGIN ISLANDS', 'ST LAWRENCE R']
water = ['GULF OF MEXICO', 'ATLANTIC NORTH', 'ATLANTIC SOUTH', 'LAKE MICHIGAN', 
'LAKE SUPERIOR', 'LAKE ERIE', 'LAKE HURON', 'LAKE ST CLAIR', 'LAKE ONTARIO', 
'E PACIFIC', 'HAWAII WATERS']

# define classification function
def classify_region(state):
    if state in territory:
        return("territory")
    elif state in water:
        return("water")
    else:
        return("state")

# apply function to each row
details_df["region_type"] = [classify_region(state) for state in details_df["STATE"]]

# check count for region_type to ensure it was added correctly
print(details_df["region_type"].value_counts())

# clean FATALITY_DATE

# convert to datetime then store as string
fatalities_df["FATALITY_DATE"] = pd.to_datetime(fatalities_df["FATALITY_DATE"], 
format="%m/%d/%Y %H:%M:%S")
fatalities_df["FATALITY_DATE"] = fatalities_df["FATALITY_DATE"]
.dt.strftime("%Y-%m-%d %H:%M:%S")

# Assess Missingness

print(details_df.isnull().sum())

# check event_id in fatalities_df
missing_id = ~fatalities_df["EVENT_ID"].isin(details_df["EVENT_ID"])
print(fatalities_df.loc[missing_id, ["EVENT_ID", "FATALITY_DATE"]])

# remove fatalities with missing event_id
fatalities_df = fatalities_df[~missing_id]

# Add Data to SQL Database

# split into dataframes based on ERD tables and convert column names to lowercase 
episodes = details_df[['EPISODE_ID', 'EPISODE_NARRATIVE']]
.drop_duplicates(subset="EPISODE_ID")
episodes.columns = episodes.columns.str.lower()

states = details_df[['STATE_FIPS', 'STATE', 'region_type']]
.drop_duplicates(subset="STATE_FIPS")
states.columns = states.columns.str.lower()

events = details_df[['EVENT_ID', 'EPISODE_ID', 'EVENT_TYPE', 'EVENT_NARRATIVE', 
'damage_property', 'damage_crops', 'TOR_F_SCALE', 'FLOOD_CAUSE', 'begin_date_time', 
'end_date_time', 'cz_timezone_offset', 'STATE_FIPS']].drop_duplicates(subset="EVENT_ID")
events.columns = events.columns.str.lower()

fatalities = fatalities_df[['FATALITY_ID', 'EVENT_ID', 'FATALITY_TYPE', 
'FATALITY_DATE', 'FATALITY_AGE', 'FATALITY_SEX', 'FATALITY_LOCATION']]
.drop_duplicates(subset="FATALITY_ID")
fatalities.columns = fatalities.columns.str.lower()

# load cleaned DataFrames into sql database 
episodes.to_sql("episodes", con, if_exists="append", index=False)
states.to_sql("states", con, if_exists="append", index=False)
events.to_sql("events", con, if_exists="append", index=False)
fatalities.to_sql("fatalities", con, if_exists="append", index=False)

# commit changes
con.commit()

# Data Checks

# (1) Rows loaded in each table match the raw data
n_events = cur.execute("SELECT COUNT(*) FROM events").fetchone()[0]
n_fatalities = cur.execute("SELECT COUNT(*) FROM fatalities").fetchone()[0]
n_raw_events = details_df["EVENT_ID"].nunique()
n_raw_fatalities = fatalities_df["FATALITY_ID"].nunique()

assert n_events == n_raw_events, f"Events table has {n_events} rows, raw data 
has {len(details_df)} rows, row counts do not match"

assert n_fatalities == n_raw_fatalities, f"Fatalities table has {n_fatalities} 
rows, loaded data has {len(fatalities_df)} rows, row counts do not match"

n_episodes = cur.execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
n_state_fips = cur.execute("SELECT COUNT(*) FROM states").fetchone()[0]
n_raw_episodes = details_df["EPISODE_ID"].nunique()
n_raw_state_fips = details_df["STATE_FIPS"].nunique()

assert n_episodes == n_raw_episodes, f"Episodes table has {n_episodes} rows, raw 
data has {n_raw_episodes} rows, row counts do not match"

assert n_state_fips == n_raw_state_fips, f"States table has {n_state_fips} rows, 
raw data has {n_raw_state_fips} rows, row counts do not match"

# (2) Every fatalities event exists in the events table
non_matches = cur.execute("SELECT count(event_id) FROM fatalities WHERE event_id
NOT IN (SELECT event_id FROM events)").fetchone()[0]

assert non_matches == 0, f"{non_matches} fatalities have no matching event" 

# (3) No value for property damage or crop damage is negative 
negative_property = cur.execute("SELECT COUNT(*) FROM events 
WHERE damage_property < 0").fetchone()[0]
negative_crops = cur.execute("SELECT COUNT(*) FROM events 
WHERE damage_crops < 0").fetchone()[0]

assert negative_property == 0 and negative_crops == 0, f"{negative_property} 
negative property damage values and {negative_crops} negative crop damage values"

# (4) No event has an end date/time before its begin date/time
wrong_dates = cur.execute("SELECT COUNT(*) FROM events 
WHERE end_date_time < begin_date_time").fetchone()[0]

assert wrong_dates == 0, f"{wrong_dates} events end before they begin"

# (5) Every events episode_id exists in the episodes table
no_match = cur.execute("SELECT count(episode_id) FROM events WHERE episode_id 
NOT IN (SELECT episode_id FROM episodes)").fetchone()[0]

assert no_match == 0, f"{no_match} events have no matching episode_id" 

# close connection
con.close()
```

**Running Test Queries on the Database**\
Create 8 queries and two indices stored in queries.sql to test the database.

```sql
-- (1) Which episode includes the most events? 
select episode_id, count(event_id) as n_events 
from events 
group by episode_id 
order by n_events desc limit 1;

-- (2) What were the top five events with the most fatalities? 
-- When did these events begin and end and what type of event were they?
select e.event_id, e.begin_date_time, e.end_date_time, e.event_type, 
count(f.fatality_id) as n_fatalities 
from events e 
join fatalities f on e.event_id = f.event_id 
group by e.event_id 
order by n_fatalities desc limit 5; 

-- (3) Out of the states where flash floods occurred, which 5 had the least?
select s.state, count(e.event_id) as n_flash_floods
from states s
join events e on e.state_fips = s.state_fips
where e.event_type = 'Flash Flood' and s.region_type = 'state'
group by s.state
order by n_flash_floods asc limit 5;

-- (4) Which event caused the highest combined property and crop damage 
-- and which state did it occur in? (events with a missing value in either column are excluded)
select e.event_id, e.event_type, e.damage_property, e.damage_crops, 
e.damage_property + e.damage_crops as total_damage, s.state
from events e 
join states s on e.state_fips = s.state_fips
order by total_damage desc limit 1;

-- (5) How many events had no fatalities? 
select count(event_id) n_events 
from events e 
where not exists (
    select 1 from fatalities f where e.event_id = f.event_id
    );

-- (6) How many tornados occurred for each tor f scale value?
select tor_f_scale, count(event_id) n_tornados
from events
where event_type = 'Tornado'
group by tor_f_scale;

-- (7) Which state had the most property damage across all five years?
select s.state, sum(e.damage_property) as property_damage
from states s 
join events e on e.state_fips = s.state_fips
group by s.state
order by property_damage desc
limit 1;

-- (8) What was the mean age of fatalities for excessive heat events?
select avg(f.fatality_age) as mean_age 
from fatalities f 
join events e on e.event_id = f.event_id 
where e.event_type = 'Excessive Heat';


-- Index 1 (plan for query 6 before and after indexing)

explain query plan
select tor_f_scale, count(event_id) n_tornados 
from events 
where event_type = 'Tornado' 
group by tor_f_scale;
-- QUERY PLAN |--SCAN events `--USE TEMP B-TREE FOR GROUP BY

create index idx_event_type on events (event_type);

explain query plan
select tor_f_scale, count(event_id) n_tornados 
from events 
where event_type = 'Tornado' 
group by tor_f_scale;
-- QUERY PLAN |--SEARCH events USING INDEX idx_event_type (event_type=?) 
--USE TEMP B-TREE FOR GROUP BY


-- Index 2 (plan for query 5 before and after indexing)

explain query plan
select count(event_id) n_events 
from events e 
where not exists (
    select 1 from fatalities f where e.event_id = f.event_id
    );
-- QUERY PLAN |--SCAN e USING COVERING INDEX idx_event_type 
--CORRELATED SCALAR SUBQUERY 1 `--SCAN f

create index idx_fatalities_events on fatalities(event_id);

explain query plan
select count(event_id) n_events 
from events e 
where not exists (
    select 1 from fatalities f where e.event_id = f.event_id
    );
-- QUERY PLAN |--SCAN e USING COVERING INDEX idx_event_type 
--CORRELATED SCALAR SUBQUERY 1 
--SEARCH f USING COVERING INDEX idx_fatalities_events (event_id=?)
```

**Creating a Lookup Function for the Database**\
Create a function that takes a state as an input and returns all events that 
occurred in that state.

```python
import sqlite3
import pandas as pd

# connect to storm data database 
con = sqlite3.connect("storm_data.db")
cur = con.cursor()

# define function event_lookup to lookup events based on user imputed state
def event_lookup(con, state):

    # convert input to all uppercase to match database format
    state = state.upper()

    # define query
    query = """
    SELECT
        s.state AS state,
        e.event_id as event_id
    FROM states s
    JOIN events e on e.state_fips = s.state_fips
    WHERE s.state = ?
    """

    # return rows of database with desired state 
    return pd.read_sql(query, con, params=(state,))

# example using California - returns all events from storm_data.db that occured in California
print(event_lookup(con, 'California'))
```

           state  event_id
0     CALIFORNIA    608010\
1     CALIFORNIA    608014\
2     CALIFORNIA    608297\
3     CALIFORNIA    608298\
4     CALIFORNIA    608299\
...          ...       ...\
9469  CALIFORNIA    993428\
9470  CALIFORNIA    993429\
9471  CALIFORNIA    993430\
9472  CALIFORNIA    993431\
9473  CALIFORNIA    993443\

[9474 rows x 2 columns]

**Analyzing Research Questions**\
Created Python script that combined queries and Python dataframes to produce 
tables and plots to answer three research questions.

```python
import sqlite3
import pandas as pd 
import numpy as np 
import matplotlib.pyplot as plt
import plotly.express as px 

# connect to database
con = sqlite3.connect("storm_data.db")
cur = con.cursor()

# (i)

# In the fatalities file, where were people when they died and does it depend on the event type? 

# query: find the number of deaths for each location for each event type
cur.execute("""
    SELECT e.event_type, f.fatality_location, COUNT(fatality_id) as n_fatalities
    FROM events e 
    JOIN fatalities f ON e.event_id = f.event_id
    WHERE f.fatality_type = 'D'
    GROUP BY e.event_type, f.fatality_location
    ORDER BY e.event_type, n_fatalities DESC
""")

# save results to dataframe 
df = pd.DataFrame(cur.fetchall(), columns=["event_type", "location", "fatalities"])

# graph: select the event types with the 10 highest overall fatalities, 
# then show a graphical representation of those fatalities split by location

# find the top 10 event types with the most fatalities overall
top_events = df.groupby('event_type')['fatalities'].sum()
.sort_values(ascending=False).reset_index().head(10)

top_df = df[df['event_type'].isin(top_events['event_type'])]

# group by event type and location
summary = top_df.groupby(['event_type', 'location'])['fatalities']
.agg(total_deaths='sum').reset_index()

# plot bar chart
fig = px.bar(summary, x='event_type', y='total_deaths', color='location',
color_discrete_sequence=px.colors.qualitative.Dark24, 
title='Fatalities by Location and Event Type', labels={'event_type' : 'Event Type', 
'total_deaths' : 'Fatality Count', 'location' : 'Location'})

# save as image
fig.write_image('../output/plot_1.png')


# (ii)

# For people that drowned due to rip currents, did fatality count differ across ages?

# query: join fatalities and events on event_id
# count total fatalities that occurred in water attributed to rip currents
cur.execute("""
    SELECT f.fatality_id, f.fatality_age
    FROM fatalities f
    JOIN events e ON e.event_id = f.event_id
    WHERE e.event_type = 'Rip Current' AND f.fatality_location = 'In Water'
""")

# create dataframe
df = pd.DataFrame(cur.fetchall(), columns=['fatality_id', 'age'])

# drop missing values
df = df.dropna()

# graph: show distribution of fatality age for rip current events
fig, ax = plt.subplots(figsize=(6,4))

# ages range from 5 to 78, choose bins of 5 years
edges = list(range(5, 85, 5))

ax.hist(df['age'], bins=edges, alpha=0.5, edgecolor='white')
ax.set_title('Distribution of Age for In-Water Rip Current Fatalities')
ax.set_xlabel('Age')
ax.set_xticks(edges)
ax.set_ylabel('Fatality Count')

# save as image
plt.tight_layout()
plt.savefig('../output/plot_2.png', dpi=150)

# calculate age group statistics
df['age_group'] = pd.cut(df['age'], bins=edges, right=False)

summary = df.groupby('age_group')['age'].agg(['count', 'mean']).reset_index()

summary['mean'] = summary['mean'].round(0)

# save to markdown
with open("../output/table_1.md", "w") as file:
    file.write(summary.to_markdown(index=False))


# (iii)

# Which event type had the highest overall cost in crop damage? 
# How is this distributed across years?

# query 1: find the event type with the overall highest crop damage
cur.execute("""
    SELECT event_type, SUM(damage_crops) as total_crop_damage
    FROM events
    GROUP BY event_type
    ORDER BY total_crop_damage DESC
    LIMIT 5
""")

# save results into a data frame
crops = pd.DataFrame(cur.fetchall())

# save output to markdown
with open ("../output/table_2.md", "w") as file:
    file.write(crops.to_markdown(index=False))

# query 2: for event type identified, extract damage and begin date information
cur.execute("""
    SELECT event_id, damage_crops, begin_date_time
    FROM events
    WHERE event_type = 'Hurricane (Typhoon)'
""")

df = pd.DataFrame(cur.fetchall(), 
columns=['event_id', 'damage_crops', 'begin_date_time'])

# extract year from begin date/time
df['year'] = df['begin_date_time'].str.extract(r'^(\d{4})')

# graph: plot property damage caused by this event type in each year
summary = df.groupby('year')['damage_crops'].sum().reset_index()

fig = px.bar(summary, x='year', y='damage_crops', 
title='Crop Damage Cost For Hurricane (Typhoon) Events Across Years', 
labels={'year' : 'Year', 'damage_crops' : 'Crop Damage Cost'})

# save as image
fig.write_image("../output/plot_3.png")

# query 3: separate damage by episode_id and state
cur.execute("""
    SELECT e.episode_id, e.event_id, e.damage_crops, e.begin_date_time, s.state
    FROM events e
    JOIN states s ON e.state_fips = s.state_fips
    WHERE e.event_type = 'Hurricane (Typhoon)'
""")

df = pd.DataFrame(cur.fetchall(), columns=['episode_id', 'event_id', 
'damage_crops', 'begin_date_time', 'state'])

# use only events that began in 2018
df['year'] = df['begin_date_time'].str.extract(r'^(\d{4})')
df_2018 = df[df['year'] == '2018']

# group damage by epsiode_id
by_episode = df_2018.groupby('episode_id')['damage_crops'].sum()
.sort_values(ascending=False).reset_index().head(5)

with open ("../output/table_3.md", "w") as file:
    file.write(by_episode.to_markdown(index=False))

# group damage by state
by_state = df_2018.groupby('state')['damage_crops'].sum()
.sort_values(ascending=False).reset_index().head(5)

with open ("../output/table_4.md", "w") as file:
    file.write(by_state.to_markdown(index=False))
```