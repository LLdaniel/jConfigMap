from lxml import etree
import requests
import json
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
import logging
from colorlog import ColoredFormatter
from pathlib import Path


# logging
logger = logging.getLogger()
logger.setLevel('INFO')

stream_handler = logging.StreamHandler()
stream_handler.setLevel('INFO')
#formatter = logging.Formatter('[%(asctime)s ::%(levelname)s:: %(name)s] %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
formatter = ColoredFormatter(
    '%(log_color)s[%(asctime)s ::%(levelname)s:: jConfigMap]%(reset)s %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    log_colors={
        'DEBUG': 'cyan',
        'INFO': 'green',
        'WARNING': 'yellow',
        'ERROR': 'red',
        'CRITICAL': 'bold_red',
    }
)
stream_handler.setFormatter(formatter)
logger.addHandler(stream_handler)

##############################################################################

def on_fpl_change(filepath: str, directory: str) -> None:
    logger.info(f".fpl file changed: {filepath}")
    write_geo_json(parsing_fpl(directory))

def parsing_fpl(directory: str) -> dict:
    locations = []
    for filepath in Path(directory).rglob("*.fpl"):
        tree = etree.parse(str(filepath))
        stations = tree.xpath("/jTrainGraph_timetable/stations//sta")

        for station in stations:    
                # Extraction from .fpl
                name = station.get("name")
                kmr = station.get("kmr")
                
                logger.debug(f"Name: {name}, kmr: {kmr}")
                
                
                # request Openrailway API for coordinates
                params = {
                    "q": name
                }
                response = requests.get("https://openrailwaymap.app/api/facility", params=params, timeout=10)
                
                response.raise_for_status()
                
                data = response.json()
                #print(data)
                
                # Extract values
                try:
                    railway_ref = data[0]["railway_ref"]
                    lat = data[0]["latitude"]
                    lon = data[0]["longitude"]
                    logger.debug(railway_ref)
                    logger.debug(lat)
                    logger.debug(lon)
                    #logger.debug()

                    # create geo-tagged dict
                    locations.append({"ref": railway_ref, "lat": lat, "lon": lon, "file": tree.docinfo.URL})
                except Exception as e:
                    logger.warning(f"'{station.get("name")}' could not be geo tagged!")
                    logger.warning(f"   Reason: {str(e)}")
                    continue
    return locations

##############################################################################

def write_geo_json(locations: dict) -> None:
    pois = []
    for i, location in enumerate(locations, start=1):
    
        poi = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [
                    location["lat"],
                    location["lon"]
                ]
            },
            "properties": {
                "id": i,
                "railway_ref": location["ref"],
                "fpl_file": location["file"]
            }
        }
    
        pois.append(poi)
    
    # Create GeoJSON structure
    geojson = {
        "type": "FeatureCollection",
        "features": pois
    }
    
    # Write JSON file
    with open("pois.geojson", "w", encoding="utf-8") as file:
        json.dump(geojson, file, indent=4, ensure_ascii=False)
        logger.info("pois.geojson written to disk")

##############################################################################

class FPLHandler(FileSystemEventHandler):
    def __init__(self, directory):
        self.directory = directory
    def on_modified(self, event):
        if not event.is_directory and event.src_path.endswith(".fpl"):
            on_fpl_change(event.src_path, directory)

    def on_created(self, event):
        if not event.is_directory and event.src_path.endswith(".fpl"):
            on_fpl_change(event.src_path, directory)

    def on_deleted(self, event):
        if not event.is_directory and event.src_path.endswith(".fpl"):
            on_fpl_change(event.src_path, directory)

##############################################################################

if __name__ == "__main__":

    directory = "./graphs"

    observer = Observer()
    observer.schedule(FPLHandler(directory), path=directory, recursive=False)

    observer.start()
    logger.info(f"Watching directory: {directory}...")

    try:
        while True:
            time.sleep(5)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()

    
