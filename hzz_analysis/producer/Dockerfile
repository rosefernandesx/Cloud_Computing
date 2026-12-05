# base on latest python file
FROM python:latest

# add  producer python program
ADD producer/producer.py ./

# install dependent libraries
RUN pip install pika uproot awkward numpy vector matplotlib

# the command to run the program
CMD [ "python", "-u", "./producer.py"]