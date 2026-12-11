from app.cms import start_cms

# host = "[::]"
PORT = 8000
if __name__ == "__main__":
    # bjoern.run(adaptor, host, port, reuse_port=True)
    # adaptor.run(host=host, port=port)
    start_cms(user_port=PORT)
