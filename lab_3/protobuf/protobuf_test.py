import messages_pb2

pb_file = messages_pb2.file()

pb_file.id = 1
pb_file.name = "test.pdf"
pb_file.type = "application/pdf"
pb_file.size = 123
encoded_pb_file = pb_file.SerializeToString()

print("Message:")
print(pb_file)
print("Encoded message:")
print(f"{encoded_pb_file} ({len(encoded_pb_file)} bytes)")

pb_file2 = messages_pb2.file()
pb_file2.ParseFromString(encoded_pb_file)

assert pb_file2.id == pb_file.id
assert pb_file2.name == pb_file.name
assert pb_file2.type == pb_file.type
assert pb_file2.size == pb_file.size
