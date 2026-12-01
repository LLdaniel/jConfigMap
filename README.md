<h1 align="center">
  <img src="assets/logo.png" width="100" height="100" alt="Logo">
  jConfigMap
</h1>

![jConfigMap Preview](assets/map.png "jConfig Preview")

## Purpose - geo referenced jTrainGraph
Time schedule creation for [Stellwerksim](https://www.stellwerksim.de) relies on [jTrainGraphs](https://www.jtraingraph.de/) and helps to visualize the schedules.

During the development, many _jTrainGraphs_ files `.fpl` are used and the directory can become quite chaotic. This is where **jConfigMap** jumps in and creates a map for geo referencing `.fpl` files.

Now you can simply navigate the map in order to search for the correct _jTrainGraph_ config file. In addition polygons are shown to indicate how much area is covered by one config file.

## Run
1. (optional) Create a python virtual environment: `pip -m venv /path/to/your/envs/jTrainGraph`
2. (optinal) Activate environment `source /path/to/your/envs/jTrainGraph/bin/activate`
3. Install `python` packages with: `pip install -r requirements.txt`
4. Start a local `http` server with: `python -m http.server 8000`
5. Put _jTrainGraph_ files into `graphs` directory
6. Start watchdog upon `graphs` directory with: `python parsing.py`
7. Access the map in your browser on URL: http://localhost:8000/jConfigMap.html

## Technical details
The map is powered by plain _JavaScript_ and _html_/_css_. Backend work for parsing `.fpl` files, fetching geo information and gep tagging is done in _python_.
The current implementation includes a watchdog on the `graphs` directory upon file changes and issues a new parsing/fetching/tagging run in the background.
