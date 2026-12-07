import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path

# SQL Database

# initialize database
con = sqlite3.connect("storm_data.db")
cur = con.cursor()

# open chema.sql file and read it into sql_script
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

# view types of files in ../data repository
for file in sorted(Path("../data").glob("*.csv.gz")):
    print(file.name)

# define function to load each file by type of data stored
def load_file(data_type):

    # identify files with specified data_type in file name
    files = sorted(Path("../data").glob(f"StormEvents_{data_type}*.csv.gz"))

    # read each file into a data frame
    data_frames = [pd.read_csv(f) for f in files]

    # use pd.concat to combine the data frames created from each file
    return pd.concat((data_frames), ignore_index=True)

# call function for details and fatalities data
details_df = load_file("details")
fatalities_df = load_file("fatalities")

# check data
print(details_df.shape)
print(fatalities_df.shape)

# Clean Data

# clean DAMAGE_PROPERTY and DAMAGE_CROPS 

# create data frame mapping each letter to its multiplier
multipliers = {"K" : 1000, "M" : 1000000, "B" : 1000000000, "" : 1}

# extract the number and letter for each value in damage_property using regex
damage_property_split = details_df["DAMAGE_PROPERTY"].str.extract(r'^(?P<number>[\d.]+)(?P<letter>[KMB]?)$')

# create new column with number multiplied by its multiplier by mapping letter to dictionary key and multiply by associated value
details_df["damage_property"] = damage_property_split["number"].astype(float) * damage_property_split["letter"].map(multipliers) 

# repeat process for damage_crops 
damage_crops_split = details_df["DAMAGE_CROPS"].str.extract(r'^(?P<number>[\d.]+)(?P<letter>[KMB]?)$')

details_df["damage_crops"] = damage_crops_split["number"].astype(float) * damage_crops_split["letter"].map(multipliers) 

# assess missingness
print(details_df["damage_property"].isnull().sum()) # 60677
print(details_df["damage_crops"].isnull().sum()) # 59297

# check true zeros 
print((details_df["damage_property"] == 0).sum()) # 180777
print((details_df["damage_crops"] == 0).sum()) # 242014

# keep missing values as NA (check that all missing values have same nan code)
print(details_df["damage_property"].unique())
print(details_df["damage_crops"].unique())

# clean BEGIN_DATE_TIME and END_DATE_TIME 

# convert to datetime format 
details_df["begin_date_time"] = pd.to_datetime(details_df["BEGIN_DATE_TIME"],  format="%d-%b-%y %H:%M:%S")
details_df["end_date_time"] = pd.to_datetime(details_df["END_DATE_TIME"],  format="%d-%b-%y %H:%M:%S")

# convert back to string
details_df["begin_date_time"] = details_df["begin_date_time"].dt.strftime("%Y-%m-%d %H:%M:%S")
details_df["end_date_time"] = details_df["end_date_time"].dt.strftime("%Y-%m-%d %H:%M:%S")

# check that it worked correctly 
print(details_df["begin_date_time"].head(3))

# clean CZ_TIMEZONE 

# check value types
print(details_df["CZ_TIMEZONE"].value_counts())

# extract time zone and offset using regex 
timezone_split = details_df["CZ_TIMEZONE"].str.extract(r'^[A-Z]{3,4}(?P<offset>[+-]?\d+)$')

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
water = ['GULF OF MEXICO', 'ATLANTIC NORTH', 'ATLANTIC SOUTH', 'LAKE MICHIGAN', 'LAKE SUPERIOR', 'LAKE ERIE', 'LAKE HURON', 'LAKE ST CLAIR', 'LAKE ONTARIO', 'E PACIFIC', 'HAWAII WATERS']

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
fatalities_df["FATALITY_DATE"] = pd.to_datetime(fatalities_df["FATALITY_DATE"], format="%m/%d/%Y %H:%M:%S")
fatalities_df["FATALITY_DATE"] = fatalities_df["FATALITY_DATE"].dt.strftime("%Y-%m-%d %H:%M:%S")

# Assess Missingness

print(details_df.isnull().sum())

# check event_id in fatalities_df
missing_id = ~fatalities_df["EVENT_ID"].isin(details_df["EVENT_ID"])
print(fatalities_df.loc[missing_id, ["EVENT_ID", "FATALITY_DATE"]])

# remove fatalities with missing event_id
fatalities_df = fatalities_df[~missing_id]

# Add Data to SQL Database

# split into dataframes based on ERD tables and convert column names to lowercase 
episodes = details_df[['EPISODE_ID', 'EPISODE_NARRATIVE']].drop_duplicates(subset="EPISODE_ID")
episodes.columns = episodes.columns.str.lower()

states = details_df[['STATE_FIPS', 'STATE', 'region_type']].drop_duplicates(subset="STATE_FIPS")
states.columns = states.columns.str.lower()

events = details_df[['EVENT_ID', 'EPISODE_ID', 'EVENT_TYPE', 'EVENT_NARRATIVE', 'damage_property', 'damage_crops', 'TOR_F_SCALE', 'FLOOD_CAUSE', 'begin_date_time', 'end_date_time', 'cz_timezone_offset', 'STATE_FIPS']]
events.columns = events.columns.str.lower()

fatalities = fatalities_df[['FATALITY_ID', 'EVENT_ID', 'FATALITY_TYPE', 'FATALITY_DATE', 'FATALITY_AGE', 'FATALITY_SEX', 'FATALITY_LOCATION']]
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

assert n_events == len(details_df), f"Events table has {n_events} rows, raw data has {len(details_df)} rows, row counts do not match"

assert n_fatalities == len(fatalities_df), f"Fatalities table has {n_fatalities} rows, loaded data has {len(fatalities_df)} rows, row counts do not match"

n_episodes = cur.execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
n_state_fips = cur.execute("SELECT COUNT(*) FROM states").fetchone()[0]
n_raw_episodes = details_df["EPISODE_ID"].nunique()
n_raw_state_fips = details_df["STATE_FIPS"].nunique()

assert n_episodes == n_raw_episodes, f"Episodes table has {n_episodes} rows, raw data has {n_raw_episodes} rows, row counts do not match"

assert n_state_fips == n_raw_state_fips, f"States table has {n_state_fips} rows, raw data has {n_raw_state_fips} rows, row counts do not match"

# (2) Every fatalities event exists in the events table
non_matches = cur.execute("SELECT count(event_id) FROM fatalities WHERE event_id NOT IN (SELECT event_id FROM events)").fetchone()[0]

assert non_matches == 0, f"{non_matches} fatalities have no matching event" 

# (3) No value for property damage or crop damage is negative 
negative_property = cur.execute("SELECT COUNT(*) FROM events WHERE damage_property < 0").fetchone()[0]
negative_crops = cur.execute("SELECT COUNT(*) FROM events WHERE damage_crops < 0").fetchone()[0]

assert negative_property == 0 and negative_crops == 0, f"{negative_property} negative property damage values and {negative_crops} negative crop damage values"

# (4) No event has an end date/time before its begin date/time
wrong_dates = cur.execute("SELECT COUNT(*) FROM events WHERE end_date_time < begin_date_time").fetchone()[0]

assert wrong_dates == 0, f"{wrong_dates} events end before they begin"

# (5) Every events episode_id exists in the episodes table
no_match = cur.execute("SELECT count(episode_id) FROM events WHERE episode_id NOT IN (SELECT episode_id FROM episodes)").fetchone()[0]

assert no_match == 0, f"{non_matches} events have no matching episode_id" 


# close connection
con.close()