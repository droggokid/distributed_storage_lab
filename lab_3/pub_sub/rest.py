from flask import Flask, jsonify
import zmq
import weather_pb2

app = Flask(__name__)


@app.get("/weather/<int:zipcode>")
def get_weather(zipcode):
    context = zmq.Context()

    socket = context.socket(zmq.REQ)
    socket.connect("tcp://localhost:5557")

    # HTTP request -> Protobuf request
    request = weather_pb2.WeatherRequest()
    request.zipcode = zipcode

    socket.send(request.SerializeToString())

    # Wait for backend
    response_bytes = socket.recv()

    response = weather_pb2.WeatherResponse()
    response.ParseFromString(response_bytes)

    socket.close()
    context.term()

    # Protobuf response -> JSON/HTTP response
    return jsonify(
        {
            "zipcode": response.zipcode,
            "average_temperature": response.average_temperature,
            "average_humidity": response.average_humidity,
        }
    )


if __name__ == "__main__":
    app.run(port=5000)
