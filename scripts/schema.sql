PRAGMA foreign_keys = ON;

CREATE TABLE episodes (
    episode_id INTEGER NOT NULL PRIMARY KEY,
    episode_narrative TEXT
);

CREATE TABLE states (
    state_fips INTEGER NOT NULL PRIMARY KEY,
    state TEXT,
    region_type TEXT
);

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

CREATE TABLE fatalities (
    fatality_id INTEGER NOT NULL PRIMARY KEY,
    event_id INTEGER NOT NULL references events(event_id),
    fatality_type TEXT,
    fatality_date TEXT,
    fatality_age INTEGER,
    fatality_sex TEXT,
    fatality_location TEXT
);