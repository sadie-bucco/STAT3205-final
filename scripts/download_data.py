# import re, requests, BeautifulSoup, and urljoin
import re
import requests 
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# define data url
url = "https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/"

# request information from html
html_content = requests.get(url).text

# use BeautifulSoup to parse through html
soup = BeautifulSoup(html_content, "html.parser")

# initialize list for downloaded files
downloads = []

# extract file links and download files for years 2016-2020 version c20261119
for a in soup.find_all("a", href=True):
    link = a["href"]
    match = re.search(r"StormEvents_(details|fatalities|locations)-ftp_v1.0_d(201[6-9]|2020)_c20261119\.csv\.gz", link)

    # download only one file for each type, year combination
    if match:
        type, year = match.group(1), match.group(2)
        if (type, year) in downloads:
            continue
        else:
            downloads.append((type, year))

        # add files to data folder
        open("../data/" + link, "wb").write(requests.get(urljoin(url,
        link)).content)

        # record exact downloaded file names/versions 
        open("../data/download_log.txt", "a").write(link + "\n")