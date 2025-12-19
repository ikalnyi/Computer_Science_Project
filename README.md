# Raspberry Pi-based fire and gas detection and alerting system
To start the project, run the following command in the terminal from the project directory:
`uvicorn main:app --host 0.0.0.0 --port 8000`.
The address 0.0.0.0 is used to enable communication within the local network.
Alternatively, the command
`uvicorn main:app --host 127.0.0.1 --port 8000`
can be used to run the application without local network communication.
