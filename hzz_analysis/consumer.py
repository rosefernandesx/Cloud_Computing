# Imports
import time
import numpy as np
import awkward as ak
import uproot
import vector
import pika
from common import *
import consumer_functions
import pickle

vector.register_awkward()
max_retries = 3 # maximum number of retries before requeuing

# Receiving from Producer
params = pika.ConnectionParameters(rabbitmq_host, heartbeat=0)
connection = pika.BlockingConnection(params)
channel = connection.channel()
channel.queue_declare(queue='atlas_root_files', durable=True)
channel.queue_declare(queue='plottings')

# process one file at a time, for scaling
channel.basic_qos(prefetch_count=1)

def process_file(file_url, sample_name):

        temp_arr = consumer_functions.perform_cuts(file_url, sample_name)

        if temp_arr is None:
                print(f"No data to publish for {sample_name}")
                return

        # Keeping only essential information in messages
        light = {"mass": temp_arr["mass"]}
        if "totalWeight" in temp_arr.fields:
                light["totalWeight"] = temp_arr["totalWeight"]

        # Publish the result here
        return ak.zip(light)

number_received = 0

def callback(ch, method, properties, body):
        global number_received
        number_received += 1
        
        message = body.decode('utf-8')

        sample_name, file_url = message.split("\t")
        print(f"Received file {number_received}: {file_url}")
        print(f"Sample: {sample_name}")

        # # Run analysis
        for attempt in range (1, max_retries + 1):
                try:
                        temp_arr = process_file(file_url, sample_name)
                        break
                except Exception as e:
                        print(f"Attempt {attempt}/{max_retries} failed for {file_url}: {type(e).__name__}: {e}")
                        time.sleep(5*attempt)

        else:
                print(f"Skipping on {file_url} for now, requeueing")
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
                return

        if temp_arr is not None:
                ch.basic_publish(exchange='',
                        routing_key = 'plottings',
                        body = pickle.dumps((sample_name, temp_arr)))

                print("Processed array sent to plotter")
        
        # # Acknowledge message
        ch.basic_ack(delivery_tag=method.delivery_tag)

        return temp_arr

channel.basic_consume(queue='atlas_root_files',
        auto_ack=False,
        on_message_callback=callback)

print(' [*] Waiting for messages. To exit press CTRL+C')
channel.start_consuming()
