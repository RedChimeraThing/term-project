import socket
import ssl
import tqdm
from pathlib import Path
import struct
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain("cert.pem", "key.pem")
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(('localhost', 8082))
server.listen(1)
conn, addr = server.accept()
client = context.wrap_socket(conn, server_side=True)
#this acts as a way to confirm data. It holds what is sent to count it against the header.
#header contains the name length which this collects fully before moving on to the rest of it.
def recv_exact(sock, n):
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n-len(buf))
        if not chunk:
            raise ConnectionError("The other side has closed the connection")
        buf.extend(chunk)
    return bytes(buf)
name_len, file_size = struct.unpack("!IQ", recv_exact(client, 12))
file_name = recv_exact(client, name_len).decode()
file_name = Path(file_name).name
progress = tqdm.tqdm(unit="B", unit_scale=True, unit_divisor=1000,
                     total=int(file_size))
remaining = file_size
with open(Path("serv") / file_name, "wb") as f:
    while remaining > 0:
        data = client.recv(min(1024, remaining))
        if not data:
            raise ConnectionError("The other side has closed the connection")
        f.write(data)
        remaining -= len(data)
        progress.update(len(data))

progress.close()
client.sendall(b"done")
client.close()

