# Analysis of NOAA Storm Data from 2016 to 2020
Final project for STAT 3205 - Data Management, Programming, and Privacy

## Project Description

This project uses the NOAA Storm Events Database to analyze weather events from 
the five year period between 2016 and 2020. Data is distributed by the NOAA as 
large CSV files, separated into event details, location, and fatalities for each 
year. This project builds a reproducible pipeline that combines data from the 
event details and fatalities files into a single SQLite database. A shell script 
downloads the most recent version of each file for the years 2016-2020, and a 
Python script loads the downloaded files into the repository. Data cleaning steps 
involve converting damage costs to numerical values, handling missing values, 
storing datetimes properly, and categorizing regions. After cleaning, the data is 
loaded into the SQLite database where it is validated with five assertion checks. 
The database has four tables: episodes, events, fatalities, and states, which are 
connected through foreign keys so that they can be queried together. A Python 
script runs SQL queries against the database and loads the results into dataframes, 
which are then used to analyze the data and create plots that answer the three 
research questions. 

## Data

NOAA Storm Data for the years 2016, 2017, 2018, 2019, and 2020.
[NOAA Storm Database](https://www.ncei.noaa.gov/access/storm-events-database/)
[NOAA Storm Database CSV Files](https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/)

## Steps to Reproduce 

To download data from website and load into SQL database:
1. bash download_data.sh
2. python3 clean_data.py

To run queries:
3. sqlite3 storm_data.db
  - .headers on
  - .mode tables
  - .read queries.sql

To produce figures and tables:
4. python3 research_questions.py

To produce report:
5. pandoc report.qmd > report.html