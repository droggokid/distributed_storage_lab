import zmq
from random import randrange
import weather_pb2

context = zmq.Context()

socket = context.socket(zmq.PUB)
socket.bind("tcp://localhost:5556")

while True:
    weather = weather_pb2.WeatherUpdate()

    weather.zipcode = randrange(1, 100000)
    weather.temperature = randrange(-80, 135)
    weather.humidity = randrange(10, 60)

    socket.send(weather.SerializeToString())
