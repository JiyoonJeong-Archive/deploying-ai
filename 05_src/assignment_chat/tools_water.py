# tools_water.py
import requests
import xml.etree.ElementTree as ET
from langchain.tools import tool

@tool
def get_usgs_water_streamflow(site_id: str = "01646500") -> str:
    """
    Queries the USGS Water Services instantaneous values database for a specific gauge station site ID.
    Default site 01646500 tracks the Potomac River near Washington, D.C.
    Returns the real-time streamflow discharge metric.
    """
    url = f"https://waterservices.usgs.gov/nwis/iv/?format=json&sites={site_id}&parameterCd=00060"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            time_series = data['value']['timeSeries']
            if time_series:
                site_name = time_series[0]['sourceInfo']['siteName']
                val_data = time_series[0]['values'][0]['value'][0]
                flow_val = val_data['value']
                return f"Station: {site_name} | Real-Time Streamflow: {flow_val} cubic feet per second."
            return "No active time-series records available for this station identifier."
        return f"USGS API error code: {response.status_code}"
    except Exception as e:
        return f"Error connecting to USGS Water Services: {str(e)}"