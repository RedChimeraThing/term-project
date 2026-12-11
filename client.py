import socket
import ssl
from pathlib import Path
import struct
context = ssl.create_default_context(cafile="cert.pem")
client = context.wrap_socket(socket.socket(socket.AF_INET, socket.SOCK_STREAM), server_hostname="localhost")
client.connect(('localhost', 8082))

#Took ages but it works
def upload():
    storloc = Path("lcl")
    files = [f.name for f in storloc.rglob("*")]
    print(f"The following local files are available for upload: {files}")
    chosen = input("Which file would you like to upload?")

    if chosen in files:
        path = storloc / chosen
        name_size = chosen.encode()
        file_size = path.stat().st_size
        client.sendall(struct.pack("!IQ" , len(name_size), file_size))
        client.sendall(name_size)
    else:
        print("That isn't an avaliable file.")
        return upload()
    with open(path, "rb") as f:
        while chunk := f.read(1024):
            client.sendall(chunk)
    done_check = client.recv(1024)
    if done_check == b"done":
        print("uploading done")
        return upload()
    else:
        print("download unconfirmed")
upload()