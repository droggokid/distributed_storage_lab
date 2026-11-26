import base64
import gevent
import gevent.pywsgi
import gevent.queue

from pathlib import Path
from lab_1.write_file import write_file
from tinyrpc.server.gevent import RPCServerGreenlets
from tinyrpc.dispatch import RPCDispatcher
from tinyrpc.protocols.jsonrpc import JSONRPCProtocol
from tinyrpc.transports.wsgi import WsgiServerTransport

dispatcher = RPCDispatcher()
transport = WsgiServerTransport(queue_class=gevent.queue.Queue)

# start wsgi server as a background-greenlet
wsgi_server = gevent.pywsgi.WSGIServer(("127.0.0.1", 8000), transport.handle)
gevent.spawn(wsgi_server.serve_forever)

rpc_server = RPCServerGreenlets(transport, JSONRPCProtocol(), dispatcher)


@dispatcher.public
def reverse_string(s):
    return s[::-1]


@dispatcher.public
def store_file(
    data,
    file_name,
):
    binary_data = base64.b64decode(data)

    safe_name = Path(file_name).name
    destination = Path("lab_2") / "received_files" / safe_name

    return write_file(binary_data, str(destination))


# in the main greenlet, run our rpc_server
rpc_server.serve_forever()
