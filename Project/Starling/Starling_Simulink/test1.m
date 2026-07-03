


% Define the port number to listen on
port = 900;

% Create a UDP object to listen on the specified port
udpObject = udpport("LocalPort", port);

% Read the incoming data
% Assuming the data sent from Python is 24 bytes (3 doubles * 8 bytes each)
data = read(udpObject, 7, "double");

% Display the received list
disp("Received list:");
disp(data);

