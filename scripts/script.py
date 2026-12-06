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

# extract file links and download files for years 2016-2020
for a in soup.find_all("a", href=True):
    link = a["href"]
    if re.search(r"StormEvents_details-ftp_v1.0_d(201[6-9]|2020)_c\d+\.csv\.gz",
    link):
        open("../data/" + link, "wb").write(requests.get(urljoin(url,
        link)).content)
        # record exact downloaded file names/versions 
        open("../data/download_log.txt", "a").write(link + "\n")