import socket
import struct

# UDP IP address and port number
UDP_IP = "127.0.0.1"
UDP_PORT = 5001

# Create a socket for UDP communication
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Bind the socket to the IP and port
sock.bind((UDP_IP, UDP_PORT))

print(f"Listening for UDP packets on {UDP_IP}:{UDP_PORT}...")

try:
    while True:
        data, addr = sock.recvfrom(1024)  # Buffer size is 1024 bytes, sufficient for most applications
        if len(data) == 88:  # Check if the length of data is 44 bytes (11 elements * 4 bytes each)
            # Unpack the data into 11 single-precision floats
            unpacked_data = struct.unpack('11d', data)
            
            print(f"Received data: {unpacked_data} from {addr}")
        else:
            print(f"Received message of unexpected length {len(data)} bytes from {addr}")
except KeyboardInterrupt:
    print("Stopped listening")
finally:
    sock.close()
