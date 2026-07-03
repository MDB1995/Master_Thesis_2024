import socket
import struct

# # UDP IP address and port number
# UDP_IP = "0.0.0.0"  # Loopback address for local communication
# UDP_PORT = 25000  # The port number should match the one in Simulink

# # Create a UDP socket
# sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# # Waypoint to send
# waypoint = [1, 1, -2]  # Example waypoint

# # Convert the waypoint into bytes
# message = struct.pack('ddd', *waypoint)

# # Send the waypoint over UDP
# sock.sendto(message, (UDP_IP, UDP_PORT))


# Create a UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Server address and port
server_address = ('localhost', 2500)

wp = [1.0,1.0, -1.0]
# Pack the list as three double-precision floats
message = struct.pack('ddd', *wp)

# Send the bytes over UDP
sock.sendto(message, server_address)

# Close the socket
sock.close()
