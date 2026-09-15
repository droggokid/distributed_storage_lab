from socket import *
from write_file import write_file

import threading, sys


s = socket(AF_INET, SOCK_STREAM)
s.bind(("", 9000))
s.listen(5)


def handle_client(c, a):
    print("Received connection from {}".format(a))

    try:
        while True:
            recved_type_bytes = c.recv(1)

            if recved_type_bytes == b"":
                break

            message_type = int.from_bytes(recved_type_bytes, byteorder=sys.byteorder)

            if message_type == 1:
                received_msg = c.recv(4096)
                filename = received_msg.decode("utf-8")

                print("Received filename: {}".format(filename))

                file_path = (
                    "/mnt/data/skole/9. Semester/Distributed Storage/lab1/received_files/"
                    + filename
                )

                file = open(file_path, "wb")

                c.sendall(b"OK")

                recved_type_bytes = c.recv(1)
                message_type = int.from_bytes(
                    recved_type_bytes, byteorder=sys.byteorder
                )

                if message_type == 2:
                    size_bytes = c.recv(4)
                    data_size = int.from_bytes(size_bytes, byteorder=sys.byteorder)

                    received = 0

                    while received < data_size:
                        chunk = c.recv(4096)

                        if chunk == b"":
                            break

                        file.write(chunk)
                        received += len(chunk)

                    file.close()

                    if received == data_size:
                        print("Received file of size: {}".format(data_size))

    finally:
        c.close()


while True:
    c, a = s.accept()
    threading.Thread(target=handle_client, args=(c, a)).start()
