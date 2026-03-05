import socket
import struct

# Fixed length of headers
HEADER_FORMAT = "BBBH"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)

# Receives and unpacks a packet from the client
# Reads the fixed length header and next the payload
# Returns a string of the header and decoded payload fields
def unpack_packet(conn, header_format): 
    # Recieving the fixed bit header
    header_data = conn.recv(HEADER_SIZE)

    # Unpacks the header fields and prints them for the user to see
    version, header_length, service_type, payload_length = struct.unpack(header_format, header_data)
    print(f"[Server] Header received: Version: {version}, Header Length: {header_length}, Service Type: {service_type}, Payload Length: {payload_length}")

    # Recieving the payload data
    payload_data = conn.recv(payload_length)
    # This decodes the payload based on the different service types (int, float, string)
    if service_type == 1:
        payload_value = struct.unpack('!i', payload_data)[0] # Unpacks integer
        print(f"[Server] Payload (int): {payload_value}")
    elif service_type == 2:
        payload_value = struct.unpack('!f', payload_data)[0] # Unpacks float
        print(f"[Server] Payload (float): {payload_value}")
    elif service_type == 3:
        payload_value = payload_data.decode('utf-8') # Unpacks utf-8 string
        print(f"[Server] Payload (string): {payload_value}")
    else: # Checks if the service type being sent is not unknown
        raise ValueError(f"Unknown service type: {service_type}")
    
    # Building the packet as a string combining all the header and payload fields
    packet_header_as_string = (f"Version = {version}, Header Length = {header_length}, Service Type = {service_type}, Payload Length = {payload_length}, Payload = {payload_value}")
    return packet_header_as_string 

if __name__ == '__main__': 
    host = 'localhost' 
    port = 12345 

    # Fixed length header -> Version (1 byte), Header Length (1 byte),
    # Service Type (1 byte), Payload Length (2 bytes)
    header_format = HEADER_FORMAT

    # Prints the server information for debugging purposes
    print(f"[Server] Starting server on {host}:{port}")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s: 
        # Finding and listening for server connection with client
        s.bind((host, port)) 
        s.listen() 
        print(f"[Server] Waiting for connection to start")

        conn, addr = s.accept() 
        with conn: 
            print(f"Connected by: {addr}") 
            while True: 
                try: 
                    # Receives and unpacks the packet of a client
                    payload_string = unpack_packet(conn, header_format)
                    print(f"[Server] Returned back: {payload_string}\n")
                    
                    # Sends the encoded payload back to the client
                    conn.sendall(payload_string.encode('utf-8')) 
                # Error handling for the try
                except: 
                    print("[Server] Connection closed or an error occurred") 
                    break 