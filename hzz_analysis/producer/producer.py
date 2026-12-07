#!/usr/bin/env python
"""
Producer file carries out the following tasks:
- reads in the ATLAS data
- extract the variables required
- packages data in messages (parallel)
- sends to RabbitMQ 
"""

import pika
import atlasopenmagic as atom
from common import *

# Reading in Data
atom.available_releases()
atom.set_release('2025e-13tev-beta')
samples = atom.build_dataset(defs, skim=skim, protocol='https', cache=True)

# Set up RabbitMQ Communication
params = pika.ConnectionParameters('rabbitmq_host', heartbeat=600)
connection = pika.BlockingConnection(params)
channel = connection.channel()
channel.queue_declare(queue='atlas_root_files', durable=True)

# # Loop over samples
# for s in samples:
    
#     # Print which sample is being processed
#     print('Processing '+s+' samples')

#     # Loop over each file
#     for val in samples[s]['list']:
#         if s == 'data':
#             prefix = "Data/" # Data prefix
#         else: # MC prefix
#             prefix = "MC/mc_"
#         fileString = val

#         channel.basic_publish(exchange='',
#                 routing_key='atlas_root_files',
#                 body=s)

#         print(f"{s} sent")

# print("All files sent!")

# connection.close()

# Send one plain-text message for every ROOT file.
number_sent = 0

for sample_name in samples:
    for file_url in samples[sample_name]["list"]:
        message = sample_name + "\t" + file_url

        channel.basic_publish(
            exchange="",
            routing_key="atlas_root_files",
            body=message.encode("utf-8"),
            properties=pika.BasicProperties(delivery_mode=2),
        )

        number_sent += 1
        print("Sent file", number_sent, ":", file_url)

print("Finished sending", number_sent, "ROOT files.")
connection.close()
