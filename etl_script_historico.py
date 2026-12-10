import pandas as pd
import requests
import urllib3
from datetime import datetime, timedelta
import json
import logging
from db import crear_tabla, guardar_en_postgres

