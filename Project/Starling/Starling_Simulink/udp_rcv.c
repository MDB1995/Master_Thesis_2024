#include <stdio.h>
#include <stdlib.h>
#include <winsock2.h>

#pragma comment(lib, "ws2_32.lib") // Link with Ws2_32.lib

#define BUFLEN 1024  // Buffer size
#define PORT 2400    // The port on which to listen for incoming data

void die(char *s) {
    printf("%s\n", s);
    exit(1);
}

int main(void) {
    WSADATA wsa;
    struct sockaddr_in si_me, si_other;
    int s, slen = sizeof(si_other), recv_len;
    char buf[BUFLEN];

    // Initialize Winsock
    printf("\nInitialising Winsock...\n");
    if (WSAStartup(MAKEWORD(2,2), &wsa) != 0) {
        printf("Failed. Error Code: %d", WSAGetLastError());
        exit(EXIT_FAILURE);
    }
    printf("Initialised.\n");

    // Create a UDP socket
    if ((s = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP)) == INVALID_SOCKET) {
        die("socket() failed with error code");
    }

    // Prepare the sockaddr_in structure
    si_me.sin_family = AF_INET;
    si_me.sin_port = htons(PORT);
    si_me.sin_addr.s_addr = htonl(INADDR_ANY);

    // Bind
    if (bind(s, (struct sockaddr *)&si_me, sizeof(si_me)) == SOCKET_ERROR) {
        die("bind() failed with error code");
    }
    printf("Listening for UDP packets on %s:%d...\n", "127.0.0.1", PORT);

    // Start listening for incoming data
    while(1) {
        fflush(stdout);

        memset(buf, '\0', BUFLEN);
        if ((recv_len = recvfrom(s, buf, BUFLEN, 0, (struct sockaddr *) &si_other, &slen)) == SOCKET_ERROR) {
            die("recvfrom() failed with error code");
        }

        // Process received packet
        if (recv_len == 88) { // Expecting 88 bytes for 11 double-precision floats
            double unpacked_data[11];
            memcpy(unpacked_data, buf, 88); // Assuming the data is correctly formatted as 11 doubles

            printf("Received data: ");
            for (int i = 0; i < 11; i++) {
                printf("%f ", unpacked_data[i]);
            }
            printf("from %s\n", inet_ntoa(si_other.sin_addr));
        } else {
            printf("Received message of unexpected length %d bytes\n", recv_len);
        }
    }

    closesocket(s);
    WSACleanup();

    return 0;
}
