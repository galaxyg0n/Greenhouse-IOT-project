from paho.mqtt import client as mqtt_client
import grovepi

import random
import time

# --- MQTT conf ---
broker = "172.16.32.5"
port = 1883
client_id = f'greenhouse-{random.randint(0, 1000)}'

# --- MQTT topics ---
air_quality_topic = f'sensors/air_quality/{client_id}'

## --- GrovePi sensor configuration ---
AIR_SENSOR_PIN = 0 # A0 Analog input

        
## --- GrovePi init ---
try:
    grovepi.pinMode(AIR_SENSOR_PIN, "INPUT")
except Exception as e:
    print(f'Error in GrovePi init: {e}')


def read_air_quality():
    try:
        sensor_value = grovepi.analogRead(AIR_SENSOR_PIN)

        AIR_QUALITY = ""

        if sensor_value > 700:
            AIR_QUALITY = "High pollution"
        
        elif sensor_value > 300:
            AIR_QUALITY = "Low pollution"

        else:
            AIR_QUALITY = "Air quality nice"

        return AIR_QUALITY
        
    
    except IOError:
        print("IO error")

    except Exception as e:
        print(f'Error: {e}')
# --------------- MQTT Section ---------------

# Connects the publisher (sensor controller) to the MQTT broker running as a
# systemctl service on the server RPI. This is the same setup as from server.py
def connect_mqtt():
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            print("[x] - Connected to MQTT Broker!")
        else:
            print("[!] - Failed to connect to MQTT Broker!")

    
    client = mqtt_client.Client(
        client_id=client_id, 
        protocol=mqtt_client.MQTTv5
    )

    client.on_connect = on_connect
    client.connect(broker, port)
    return client


# Handles publishing to the MQTT broker from the sensor controller. Right now
# it publishes random sensor data for testing
def publish(client):
    while True:
        try:
            air_quality = read_air_quality()

            print(f'Reading: Air={air_quality}')

            publish_results = {}

            if air_quality is not None:
                air_quality_msg = f'{air_quality}'
                info = client.publish(air_quality_topic, air_quality_msg)
                publish_results[air_quality_topic]= (info, air_quality_msg)

            for topic, (info, msg) in publish_results.items():
                if info.rc == mqtt_client.MQTT_ERR_SUCCESS:
                    print(f'[x] - Sent `{msg}` to topic `{topic}`')
                else:
                    print(f'[!] - Failed to send message to topic `{topic}` (RC: {info.rc})')


            time.sleep(5)

        except KeyboardInterrupt:
            print("\nKilling the program...")
            break

        except Exception as e:
            print(f'An error has occurred in publish loop: {e}')
            time.sleep(5)


def run():
    client = connect_mqtt()
    client.loop_start()

    publish(client)
    
    client.loop_stop()
    


if __name__ == "__main__":
    run()
