import folium
import datetime
import requests
import psutil  # For network connection details
from selenium import webdriver
import time
import os  # For file path management
import speedtest  # For internet speed test
import numpy as np 


def locationCoordinates():
    try:
        response = requests.get('https://ipinfo.io')
        data = response.json()
        loc = data['loc'].split(',')
        lat, long = float(loc[0]), float(loc[1])
        city = data.get('city', 'Unknown')
        state = data.get('region', 'Unknown')
        isp = data.get('org', 'Unknown')  # Fetch the ISP information
        return lat, long, city, state, isp
    except Exception as e:
        print("Failed to fetch location coordinates:", e)
        return None

def get_network_type():
    # Check active network interfaces for common Wi-Fi indicators
    for interface, addrs in psutil.net_if_addrs().items():
        if "Wi-Fi" in interface or "wlan" in interface.lower():
            return "Wi-Fi"
    # If no Wi-Fi interface is found, assume Ethernet
    return "Ethernet or Unknown"

def get_internet_speed():
    try:
        st = speedtest.Speedtest()
        st.get_best_server()
        download_speed = st.download() / 1_000_000  # Convert to Mbps
        upload_speed = st.upload() / 1_000_000  # Convert to Mbps
        ping = st.results.ping
        return download_speed, upload_speed, ping
    except Exception as e:
        print("Failed to get internet speed:", e)
        return None, None, None

def gps_locator():
    obj = folium.Map(location=[20.5937, 78.9629], zoom_start=3)
    try:
        output_dir = "C:/screenmini"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Fetch the coordinates
        coordinates = locationCoordinates()
        if coordinates is None:
            print("Failed to retrieve location data.")
            return None

        lat, long, city, state, isp = coordinates
        network_type = get_network_type()
        download_speed, upload_speed, ping = get_internet_speed()

        print("You are in {}, {}".format(city, state))
        print("Your latitude = {} and longitude = {}".format(lat, long))
        print("Internet Service Provider:", isp)
        print("Network Type:", network_type)
        print("Download Speed: {:.2f} Mbps".format(download_speed if download_speed else 0))
        print("Upload Speed: {:.2f} Mbps".format(upload_speed if upload_speed else 0))
        print("Ping: {:.2f} ms".format(ping if ping else 0))
        
        # Add marker on the map
        folium.Marker([lat, long], popup=f'Current Location: {city}, {state}').add_to(obj)

        # Define the file path
        file_name = os.path.join(output_dir, "location_" + str(datetime.date.today()) + ".html")
        
        # Save the map to the specified file
        obj.save(file_name)
        print(f"Map saved successfully to {file_name}")
        return file_name
    except Exception as e:
        print("Error generating map:", e)
        return None

if __name__ == "__main__":
    print("-----GPS using Python----\n")
    page = gps_locator()
    
    if page:
        print("\nOpening file in browser.....")
        try:
            dr = webdriver.Chrome()
            dr.get("file://" + page)
            time.sleep(60)  # Adjust the time as necessary for viewing
            dr.quit()
            print("\nBrowser closed.......")
        except Exception as e:
            print("Failed to open map in browser:", e)
    else:
        print("Failed to generate map or open browser.")
