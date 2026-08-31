from socket import *
import random
import sys

MESSAGE_TYPE_STRING = 1
MESSAGE_TYPE_BINARY = 2

s = socket(AF_INET, SOCK_STREAM)
s.connect(("localhost", 9000))

while True:
    filename = input("Enter filename: ")

    if filename == "exit":
        break

    try:
        with open(filename, "rb") as f:
            bytes_to_send = f.read()
    except FileNotFoundError:
        print("File not found")
        continue

    s.sendall(MESSAGE_TYPE_STRING.to_bytes(1, sys.byteorder))
    s.sendall(filename.encode("utf-8"))

    response = s.recv(2)

    if response != b"OK":
        s.close()
        continue

    s.sendall(MESSAGE_TYPE_BINARY.to_bytes(1, sys.byteorder))

    data_size = len(bytes_to_send)
    s.sendall(data_size.to_bytes(4, sys.byteorder))

    for i in range(0, data_size, 4096):
        s.sendall(bytes_to_send[i : i + 4096])

s.close()

# if user_input == "1":
#    message = input("Enter message: ")
#    bytes_to_send = message.encode("utf-8")[:4096]
#
#    s.sendall(MESSAGE_TYPE_STRING.to_bytes(1, sys.byteorder))
#
#    s.sendall(bytes_to_send)
#
# elif user_input == "2":
#    bytes_to_send = random.randbytes(random.randint(1, 100))
#
#   s.sendall(MESSAGE_TYPE_BINARY.to_bytes(1, sys.byteorder))
#
#    data_size = len(bytes_to_send)
#    s.sendall(data_size.to_bytes(4, sys.byteorder))
#
#    s.sendall(bytes_to_send)
