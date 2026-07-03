import socket
import struct

# TCP server's IP address and port number
TCP_IP = 'localhost'  # Change this to the server's IP address
TCP_PORT = 31516       # Change this to the server's port number

# Create a socket for TCP communication
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Connect the socket to the server
sock.connect((TCP_IP, TCP_PORT))

try:
    while True:
        # Receive data from the server
        data = sock.recv(88)  # Expecting 88 bytes for 11 double-precision floats
        
        # Check if the correct amount of data was received
        if len(data) == 88:
            # Unpack the data into 11 double-precision floats
            unpacked_data = struct.unpack('11d', data)
            print("Received data:", unpacked_data)
        else:
            print("Received data of unexpected length:", len(data))
        
        # Optionally, break the loop or add conditions for stopping
        # For example: if not data: break

except Exception as e:
    print("Error:", e)
finally:
    # Close the socket when done
    sock.close()
