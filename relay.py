#!/usr/bin/env python3
"""Community relay (stdlib only). python3 relay.py [--port 8765] [--cert c.pem --key k.pem] [--no-auth]"""
import argparse, asyncio, json, re, secrets, ssl, time, urllib.parse, urllib.request

clients = {}  # writer -> name

def verify(name, server_id):
    q = urllib.parse.urlencode({"username": name, "serverId": server_id})
    url = "https://sessionserver.mojang.com/session/minecraft/hasJoined?" + q
    with urllib.request.urlopen(url, timeout=10) as r:
        return json.load(r)["name"] if r.status == 200 else None

def send(w, **msg):
    if w.transport.get_write_buffer_size() > 65536:
        w.close()  # drop clients that stop reading
        return
    w.write((json.dumps(msg) + "\n").encode())

def broadcast(**msg):
    for w in list(clients):
        send(w, **msg)

async def handle(reader, writer):
    name = None
    try:
        server_id = secrets.token_hex(20)
        send(writer, type="hello", serverId=server_id)
        login = json.loads(await asyncio.wait_for(reader.readline(), 20))
        claimed = str(login.get("name", ""))
        if not re.fullmatch(r"\w{1,16}", claimed, re.ASCII):
            return
        name = claimed if ARGS.no_auth else await asyncio.to_thread(verify, claimed, server_id)
        if not name or len(clients) >= ARGS.max_clients:
            return
        for w, n in list(clients.items()):
            if n == name:
                clients.pop(w)
                w.close()
        clients[writer] = name
        send(writer, type="welcome")
        broadcast(type="info", text=f"{name} joined ({len(clients)} online)")
        recent = []
        while line := await reader.readline():
            now = time.monotonic()
            recent = [t for t in recent if now - t < 5]
            if len(recent) >= 5:
                send(writer, type="info", text="Slow down.")
                continue
            recent.append(now)
            msg = json.loads(line)
            if msg.get("type") == "online":
                send(writer, type="info", text="Online: " + ", ".join(sorted(clients.values())))
            elif msg.get("type") == "chat":
                text = re.sub(r"[\x00-\x1f\x7f§]", "", str(msg.get("text", "")))[:200].strip()
                if text:
                    broadcast(type="chat", name=name, text=text)
    except Exception as e:
        print("client error:", type(e).__name__)
    finally:
        if clients.pop(writer, None):
            broadcast(type="info", text=f"{name} left")
        writer.close()

async def main():
    tls = None
    if ARGS.cert:
        tls = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        tls.load_cert_chain(ARGS.cert, ARGS.key)
    server = await asyncio.start_server(handle, "0.0.0.0", ARGS.port, ssl=tls, limit=2048)
    print("listening on", ARGS.port)
    async with server:
        await server.serve_forever()

p = argparse.ArgumentParser()
p.add_argument("--port", type=int, default=8765)
p.add_argument("--cert")
p.add_argument("--key")
p.add_argument("--max-clients", type=int, default=500)
p.add_argument("--no-auth", action="store_true", help="local testing only")
ARGS = p.parse_args()
asyncio.run(main())
