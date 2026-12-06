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