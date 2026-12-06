PRAGMA foreign_keys = ON;

CREATE TABLE episodes (
    episode_id INTEGER NOT NULL PRIMARY KEY,
    episode_narrative TEXT
);

CREATE TABLE states (
    state_fips INTEGER NOT NULL PRIMARY KEY,
    state TEXT
);

CREATE TABLE events (
    event_id INTEGER NOT NULL PRIMARY KEY,
    episode_id INTEGER NOT NULL REFERENCES episodes(episode_id),
    event_type TEXT NOT NULL,
    event_narrative TEXT,
    damage_property INTEGER,
    damage_crops INTEGER,
    tor_f_scale TEXT,
    flood_cause TEXT,
    begin_date_time DATETIME NOT NULL,
    end_date_time DATETIME NOT NULL,
    cz_timezone_offset INTEGER,
    cz_timezone_abbr TEXT,
    state_fips INTEGER REFERENCES states(state_fips)
);

CREATE TABLE fatalities (
    fatality_id INTEGER NOT NULL PRIMARY KEY,
    event_id INTEGER NOT NULL references events(event_id),
    fatality_type TEXT,
    fatality_date DATETIME,
    fatality_age INTEGER,
    fatality_sex TEXT,
    fatality_location TEXT
);