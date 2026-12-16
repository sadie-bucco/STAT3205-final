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

# graph: select the event types with the 10 highest overall fatalities, then show a graphical representation of those fatalities split by location

# find the top 10 event types with the most fatalities overall
top_events = df.groupby('event_type')['fatalities'].sum().sort_values(ascending=False).reset_index().head(10)

top_df = df[df['event_type'].isin(top_events['event_type'])]

# group by event type and location
summary = top_df.groupby(['event_type', 'location'])['fatalities'].agg(total_deaths='sum').reset_index()

# plot bar chart
fig = px.bar(summary, x='event_type', y='total_deaths', color='location', color_discrete_sequence=px.colors.qualitative.Dark24, title='Fatalities by Location and Event Type', labels={'event_type' : 'Event Type', 'total_deaths' : 'Fatality Count (1 person = 1 fatality)', 'location' : 'Fatality Location'})

# save as image
fig.write_image('../output/plot_1.png')


# (ii)

# For people that drowned due to rip currents, did fatality count differ across ages?

# query: join fatalities and events on event_id, count total fatalities that occurred in water attributed to rip currents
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
ax.set_xlabel('Age (in years)')
ax.set_xticks(edges)
ax.set_ylabel('Fatality Count (1 person = 1 fatality)')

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

# Which event type had the highest overall cost in crop damage? How is this distributed across years?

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

df = pd.DataFrame(cur.fetchall(), columns=['event_id', 'damage_crops', 'begin_date_time'])

# extract year from begin date/time
df['year'] = df['begin_date_time'].str.extract(r'^(\d{4})')

# graph: plot property damage caused by this event type in each year
summary = df.groupby('year')['damage_crops'].sum().reset_index()

fig = px.bar(summary, x='year', y='damage_crops', title='Crop Damage Cost For Hurricane (Typhoon) Events Across Years', labels={'year' : 'Year', 'damage_crops' : 'Crop Damage Cost (USD)'})

# save as image
fig.write_image("../output/plot_3.png")

# query 3: separate damage by episode_id and state
cur.execute("""
    SELECT e.episode_id, e.event_id, e.damage_crops, e.begin_date_time, s.state
    FROM events e
    JOIN states s ON e.state_fips = s.state_fips
    WHERE e.event_type = 'Hurricane (Typhoon)'
""")

df = pd.DataFrame(cur.fetchall(), columns=['episode_id', 'event_id', 'damage_crops', 'begin_date_time', 'state'])

# use only events that began in 2018
df['year'] = df['begin_date_time'].str.extract(r'^(\d{4})')
df_2018 = df[df['year'] == '2018']

# group damage by epsiode_id
by_episode = df_2018.groupby('episode_id')['damage_crops'].sum().sort_values(ascending=False).reset_index().head(5)

with open ("../output/table_3.md", "w") as file:
    file.write(by_episode.to_markdown(index=False))

# group damage by state
by_state = df_2018.groupby('state')['damage_crops'].sum().sort_values(ascending=False).reset_index().head(5)

with open ("../output/table_4.md", "w") as file:
    file.write(by_state.to_markdown(index=False))