import sqlite3
import pandas as pd

# connect to storm data database 
con = sqlite3.connect("storm_data.db")
cur = con.cursor()

# define function event_lookup to lookup events based on user imputed state
def event_lookup(con, state):

    # convert input to all uppercase to match database format
    state = state.upper()

    # define query
    query = """
    SELECT
        s.state AS state,
        e.event_id as event_id
    FROM states s
    JOIN events e on e.state_fips = s.state_fips
    WHERE s.state = ?
    """

    # return rows of database with desired state 
    return pd.read_sql(query, con, params=(state,))

# example using California - returns all events from storm_data.db that occured in California
print(event_lookup(con, 'California'))