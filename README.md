# Analysis of NOAA Storm Data from 2016 to 2020
Final project for STAT 3205 - Data Management, Programming, and Privacy

## Project Description

This project uses the NOAA Storm Events Database to analyze weather events from 
the five year period between 2016 and 2020. Data is distributed by the NOAA as 
large CSV files, separated into event details, location, and fatalities for each 
year. This project builds a reproducible pipeline that combines data from the 
event details and fatalities files into a single SQLite database. A shell script [download_data.sh](scripts/download_data.sh) downloads the most recent version of 
each file for the years 2016-2020 to the repository, and a Python script 
[clean_data.py](scripts/clean_data.py) selects the files to be cleaned and 
loaded into the database. Data cleaning steps involve converting damage costs to 
numerical values, handling missing values, storing datetimes properly, and 
categorizing regions. After cleaning, the data is loaded into the SQLite database 
where it is validated with five assertion checks. The database is constructed using [schema.sql](scripts/schema.sql) and has four tables: episodes, events, fatalities, 
and states, which are connected through foreign keys so that they can be queried 
together. A Python script [research_questions.py](scripts/research_question.py) 
runs SQL queries against the database and loads the results into dataframes, 
which are then used to analyze the data and create plots that answer the three 
research questions. 

## Data

NOAA Storm Data for the years 2016, 2017, 2018, 2019, and 2020.\
[NOAA Storm Database](https://www.ncei.noaa.gov/access/storm-events-database/)\
[NOAA Storm Database CSV Files](https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/)

## Steps to Reproduce 

Prerequisites: Python3, Git, SQLite3, curl, and pandoc

1. Clone repository into git: `git clone https://github.com/sadie-bucco/STAT3205-final.git`
2. Move to repository folder: `cd ./STAT3205-final`
3. Create virtual environment: `python3 -m venv .venv`
4. Activate virtual environment: `source .venv/bin/activate`
5. Install required packages: `pip install -r requirements.txt`
6. Move to scripts folder: `cd ./scripts`
7. Download files from NOAA Storm Events Database: `bash download_data.sh`
8. Clean data in Python and load into SQLite database: `python3 clean_data.py`
9. (Additional exploration) Open database in SQLite: `sqlite3 storm_data.db`
  - Turn headers on: `.headers on`
  - Turn table mode on: `.mode table`
  - Run additional queries: `.read queries.sql`
  - Quit: `.quit`
10. Produce figures and tables in output/: `python3 research_questions.py`
11. Exit scripts folder: `cd ../`
12. Render the report file: `pandoc report.md > report.html`
13. Open `report.html` in browser