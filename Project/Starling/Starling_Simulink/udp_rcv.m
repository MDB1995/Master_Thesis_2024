% Parameters
udpPort = 25000; % Example port number, match this with your Simulink sender
udpObj = udpport("LocalPort", udpPort);

% Listening loop
disp('Listening for UDP data...');
while true
    % Check for available data
    dataAvailable = udpObj.NumBytesAvailable;
    if dataAvailable > 0
        % Read data
        data = read(udpObj, dataAvailable, "double");
        % Process data as needed
        disp('Received UDP data:');
        disp(data);
    end
    pause(1); % Adjust pause as needed based on your data rate requirements
end
