import sqlite3
import pandas as pd 
import numpy as np 
import matplotlib.pyplot as plt
from scipy.stats import norm 
import plotly.express as px 
import os

# make output folder for tables and figures
os.makedirs("../output", exist_ok=True)

# connect to database
con = sqlite3.connect("storm_data.db")
cur = con.cursor()

# (i) In the fatalities file, where were people when they died and does it depend on the event type? 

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

df.to_html("../output/table_1.html", index=False)

# graph: select the event types with the 10 highest overall fatalities, then show a graphical representation of those fatalities split by location

# find the top 10 event types with the most fatalities overall
top_events = df.groupby('event_type')['fatalities'].sum().nlargest(10).index
top_df = df[df['event_type'].isin(top_events)]

# group by event type and location
summary = top_df.groupby(['event_type', 'location'])['fatalities'].agg(total_deaths='sum').reset_index()

# plot bar chart
fig = px.bar(summary, x='event_type', y='total_deaths', color='location', color_discrete_sequence=px.colors.qualitative.Dark24, title='Fatalities by Location and Event Type', labels={'event_type' : 'Event Type', 'total_deaths' : 'Fatality Count', 'location' : 'Location'})

# save to html file
fig.write_html('../output/plot_1.html')


# (ii) For people that drowned due to rip currents, did fatality count differ across ages?

# query: join fatalities and events on event_id, group by event_type, count total fatalities
cur.execute("""
    SELECT f.fatality_id, f.fatality_age
    FROM fatalities f
    JOIN events e ON e.event_id = f.event_id
    WHERE e.event_type = 'Rip Current' AND f.fatality_location = 'In Water'
""")

# drop fatalities with missing age values
df = pd.DataFrame(cur.fetchall(), columns=['fatality_id', 'age']).dropna()

# graph: show distribution of fatality age for rip current events
fig, ax = plt.subplots(figsize=(6,4))

# ages range from 5 to 78, choose 15 bins where each bin is roughly 5 years
ax.hist(df['age'], bins=15, alpha=0.5, edgecolor='white')
ax.set_title('Distribution of Age for In-Water Rip Current Fatalities')
ax.set_xlabel('Age')
ax.set_xticks(range(0, 81, 10))
ax.set_ylabel('Fatality Count')

plt.tight_layout()
plt.savefig('../output/plot_2.png', dpi=150)


# (iii) Which event type had the highest overall cost in crop damage? How is this distributed across years?

# query: find event type with the overall highest crop damage
cur.execute("""
    SELECT event_type, SUM(damage_crops) as total_crop_damage
    FROM events
    GROUP BY event_type
    ORDER BY total_crop_damage DESC
    LIMIT 1
""")

crops = pd.DataFrame(cur.fetchall())
crops.to_html("../output/table_3.html", index=False)

# query: for event type identified, extract damage and begin date information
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

fig = px.bar(summary, x='year', y='damage_crops', title='Crop Damage Cost For Hurricane (Typhoon) Events Across Years', labels={'year' : 'Year', 'damage_crops' : 'Crop Damage Cost'})

# save to html file
fig.write_html("../output/plot_3.html")