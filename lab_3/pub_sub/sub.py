import zmq
import weather_pb2

context = zmq.Context()

# Receive weather updates from publisher
weather_socket = context.socket(zmq.SUB)
weather_socket.connect("tcp://localhost:5556")
weather_socket.setsockopt_string(zmq.SUBSCRIBE, "")

# Receive requests from Flask
api_socket = context.socket(zmq.REP)
api_socket.bind("tcp://localhost:5557")

print("Backend running")

while True:
    # Wait for request from Flask
    request_bytes = api_socket.recv()

    request = weather_pb2.WeatherRequest()
    request.ParseFromString(request_bytes)

    zipcode = request.zipcode

    print(f"Request received for zipcode {zipcode}")

    total_temperature = 0
    total_humidity = 0
    count = 0

    # Collect 10 matching weather updates
    while count < 10:
        message = weather_socket.recv()

        weather = weather_pb2.WeatherUpdate()
        weather.ParseFromString(message)

        if weather.zipcode != zipcode:
            continue

        total_temperature += weather.temperature
        total_humidity += weather.humidity
        count += 1

        print(f"{zipcode}: {count}/10")

    # Build response
    response = weather_pb2.WeatherResponse()

    response.zipcode = zipcode
    response.average_temperature = total_temperature / count
    response.average_humidity = total_humidity / count

    # Send response back to Flask
    api_socket.send(response.SerializeToString())
