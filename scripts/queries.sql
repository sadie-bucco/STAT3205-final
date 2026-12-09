-- (1) Which episode includes the most events? 
select episode_id, count(event_id) as n_events
from events
group by episode_id 
order by n_events desc limit 1;

-- (2) What were the top five events with the most fatalities? When did these events begin and end and what type of event were they?
select e.event_id, e.begin_date_time, e.end_date_time, e.event_type, count(f.fatality_id) as n_fatalities
from events e
join fatalities f on e.event_id = f.event_id
group by e.event_id
order by n_fatalities desc limit 5;

-- (3) Out of the states where flash floods occurred, which 5 had the least?
select s.state, count(e.event_id) as n_flash_floods
from states s
join events e on e.state_fips = s.state_fips
where e.event_type = 'Flash Flood' and s.region_type = 'state'
group by s.state
order by n_flash_floods asc limit 5;

-- (4) Which event caused the highest combined property and crop damage and which state did it occur in? (events with a missing value in either column are excluded)
select e.event_id, e.event_type, e.damage_property, e.damage_crops, e.damage_property + e.damage_crops as total_damage, s.state
from events e 
join states s on e.state_fips = s.state_fips
order by total_damage desc limit 1;

-- (5) How many events had no fatalities? 
select count(event_id) n_events 
from events e 
where not exists (
    select 1 from fatalities f where e.event_id = f.event_id
    );

-- (6) How many tornados occurred for each tor f scale value?
select tor_f_scale, count(event_id) n_tornados
from events
where event_type = 'Tornado'
group by tor_f_scale;

-- (7) Which state had the most property damage across all five years?
select s.state, sum(e.damage_property) as property_damage
from states s 
join events e on e.state_fips = s.state_fips
group by s.state
order by property_damage desc
limit 1;

-- (8) What was the mean age of fatalities for excessive heat events?
select avg(f.fatality_age) as mean_age 
from fatalities f 
join events e on e.event_id = f.event_id 
where e.event_type = 'Excessive Heat';


-- Index 1 (plan for query 6 before and after indexing)

explain query plan
select tor_f_scale, count(event_id) n_tornados 
from events 
where event_type = 'Tornado' 
group by tor_f_scale;
-- QUERY PLAN |--SCAN events `--USE TEMP B-TREE FOR GROUP BY

create index idx_event_type on events (event_type);

explain query plan
select tor_f_scale, count(event_id) n_tornados 
from events 
where event_type = 'Tornado' 
group by tor_f_scale;
-- QUERY PLAN |--SEARCH events USING INDEX idx_event_type (event_type=?) `--USE TEMP B-TREE FOR GROUP BY


-- Index 2 (plan for query 5 before and after indexing)

explain query plan
select count(event_id) n_events 
from events e 
where not exists (
    select 1 from fatalities f where e.event_id = f.event_id
    );
-- QUERY PLAN |--SCAN e USING COVERING INDEX idx_event_type `--CORRELATED SCALAR SUBQUERY 1 `--SCAN f

create index idx_fatalities_events on fatalities(event_id);

explain query plan
select count(event_id) n_events 
from events e 
where not exists (
    select 1 from fatalities f where e.event_id = f.event_id
    );
-- QUERY PLAN |--SCAN e USING COVERING INDEX idx_event_type `--CORRELATED SCALAR SUBQUERY 1 `--SEARCH f USING COVERING INDEX idx_fatalities_events (event_id=?)