# STAT3205 Final Project
Final project for STAT 3205 - Introduction to Data Management

## Project Description



## Data

NOAA Storm Data for the years 2016, 2017, 2018, 2019, and 2020

## Steps to Reproduce 

To download data from website and load into SQL database:
1. bash download_data.sh
2. python3 clean_data.py

To run queries:
1. sqlite3 storm_data.db
  - .headers on
  - .mode tables
  - .read queries.sql

  To produce figures and tables:
  1. python3 research_questions.py