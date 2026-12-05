# base on latest python file
FROM python:latest

# add consumer python program
ADD consumer/consumer.py ./

# install dependent libraries
RUN pip install pika uproot awkward numpy matplotlib vector

# the command to run the program
CMD [ "python", "-u", "./consumer.py"]
