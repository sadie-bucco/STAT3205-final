# make data directory
mkdir -p ../data

# make output directory for later use
mkdir -p ../output

# link website using curl 
data_site="https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/"
curl "$data_site" > files.html

# find files for chosen years by name
files=$(grep -oE "StormEvents_(details|fatalities)-ftp_v1\.0_d(201[6-9]|2020)_c[0-9]{8}\.csv\.gz" files.html | sort | uniq)

# extract most recent version to use for all files (last version listed)
version=$(echo "$files" | tail -1 | grep -oE "[0-9]{8}")

# use only files with the selected version
selected=$(echo "$files" | grep _c"$version")

# for loop to download files for selected years 
for name in $selected
do
    curl "$data_site$name" > "../data/$name"
    echo "$name" >> "../data/download_log.txt"
done