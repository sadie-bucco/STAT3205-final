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

## Year Decision

Contains the year 2017 which had the longest streak of consecutive
hurricanes since 1966 and contained multiple major hurricanes including Harvey,
Irma, and Maria, which resulted in billions of dollars of collective damage.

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

