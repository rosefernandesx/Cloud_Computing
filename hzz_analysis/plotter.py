#!/usr/bin/env python
"""
Plotter file carries out:
- plotting of data upon receival from 'producer'
- view plot as it forms in HTML
"""

import pika
import atlasopenmagic as atom
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as AutoMinorLocator
from common import *
from pathlib import Path
import plotter_func
import awkward as ak
import pickle
import threading
import http.server
import functools

matplotlib.use("Agg")

# Store histograms from consumer
all_samples = {}
messages_received = 0

# Create output folder
Path("output").mkdir(exist_ok=True)
plot_file = Path("output/output_plot.png")
html_file = Path("output/index.html")

def write_html(n):
        html = ("<html><head><meta http-equiv='refresh' content='3'><title>HZZ analysis</title></head>"
                "<body style='font-family:sans-serif;text-align:center'>"
                "<h2>H &rarr; ZZ* &rarr; 4l analysis</h2>"
                "<p>Files processed so far: " + str(n) + "</p>"
                "<img src='output_plot.png?n=" + str(n) + "' style='max-width:90%'>"
                "</body></html>")
        html_file.write_text(html)

write_html(0)

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory="output")
server = http.server.ThreadingHTTPServer(("0.0.0.0", 8000), handler)
threading.Thread(target=server.serve_forever, daemon=True).start()

# Receive data from 'producer'
params = pika.ConnectionParameters(rabbitmq_host, heartbeat=600)
connection = pika.BlockingConnection(params)
channel = connection.channel()

channel.queue_declare(queue='plottings')

messages_received = 0

def callback(ch, method, properties, body):

        global messages_received

        print ("Message Received!")

        messages_received += 1

        sample_name, temp_arr = pickle.loads(body)
        print("Received sample: ", sample_name)
        print("Received events: ", len(temp_arr))
        print(f"Unpickled message: {messages_received}")

        # store the array under its sample, then plot everything received so far
        if sample_name not in all_samples:
                all_samples[sample_name] = []
        all_samples[sample_name].append(temp_arr)

        # Plot
        data = plotter_func.get_data(all_samples)
        plotter_func.update_plot(data)
        write_html(messages_received)

        ch.basic_ack(delivery_tag=method.delivery_tag)

channel.basic_consume(queue='plottings',
        auto_ack=False,
        on_message_callback=callback)

print(' [*] Waiting for messages. To exit press CTRL+C')
channel.start_consuming()

