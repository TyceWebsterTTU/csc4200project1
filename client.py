import argparse 
import socket 
import struct 

# Fixed length of headers
HEADER_FORMAT = "BBBH"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)


# This function creates a network packet with a fixed length header and variable length payload
def create_packet(version, header_length, service_type, payload): 
    # Encodes the payload based on the varying service type
    if service_type == 1:
        encoded_payload = struct.pack('!i', int(payload)) # Encode as a integer
        print(f"[Client] Payload (int): {encoded_payload}")
    elif service_type == 2:
        encoded_payload = struct.pack('!f', float(payload)) # Encode as a float
        print(f"[Client] Payload (float): {encoded_payload}")
    elif service_type == 3:
        encoded_payload = payload.encode('utf-8') # Encode as a utf-8 string
        print(f"[Client] Payload (string): {encoded_payload}")
    else: # Check if the wrong service type was inputted
        raise ValueError(f"Unsupported service type: {service_type}.")
    
    payload_length = len(encoded_payload)
    # Pack the fixed length header
    header = struct.pack(HEADER_FORMAT, version, header_length, service_type, payload_length)
    # Combine the header and the encoded payload into a single packet
    packet = header + encoded_payload
    return packet 

if __name__ == '__main__': 
    # This parses all the command line arguments
    parser = argparse.ArgumentParser(description="Client for packet creation and sending.") 
    parser.add_argument('--version', type=int, required=True, help='Packet version') 
    parser.add_argument('--header_length', type=int, required=True, help='Length of the packet header') 
    parser.add_argument('--service_type', type=int, required=True, help='Service type of the payload (1 for int, 2 for float, 3 for string)') 
    parser.add_argument('--payload', type=str, required=True, help='Payload to be packed into the packet') 
    parser.add_argument('--host', type=str, default='localhost', help='Server host') 
    parser.add_argument('--port', type=int, default=12345, help='Server port') 

    args = parser.parse_args() 
    
    # Builds the packet from the command line arguments
    try:
        packet = create_packet(args.version, args.header_length, args.service_type, args.payload) 
        print(f"[Client] Packer created ({len(packet)} bytes): {packet.hex()}")
    # Error handling for the try
    except ValueError as e:
        print(f"[Client] Error creating packet: {e}")
        exit(1)

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            # Connects to the server
            s.connect((args.host, args.port))
            print(f"[Client] Connected to {args.host}:{args.port}") # Prints the host and port of the server being connected to
            # Sends the packet
            s.sendall(packet)
            print("[Client] Packet sent. Waiting for sever to respond")
            # Receieves the response of the packet where the header is first, then the payload
            # Receiving the header
            response_header = s.recv[HEADER_SIZE]
            version, header_length, service_type, resp_payload_length = struct.unpack(HEADER_FORMAT, response_header)
            # Receiving the payload
            payload_response = s.recv(resp_payload_length)
            # Prints the header and payload information from the packet
            print(f"[Client] Header: Version={version}, Header Length = {header_length}, Service Type = {service_type}, Payload Length = {resp_payload_length}")
            print(f"[Client] Payload: {payload_response.decode('utf-8')}")
    # Error handling for the try
    except ConnectionError as e:
        print(f"[Client] Connection error: {e}")
        exit(1)
    except Exception as e:
        print(f"[Client] Unexpected error: {e}")
        exit(1)

    print("[Client] Done. Exiting now")