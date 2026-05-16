import os
import paramiko
import getpass

class ConnectionPool:
    def __init__(self):
        self._clients = {}

    def get(self, env, server_cfg):
        if env in self._clients:
            client = self._clients[env]
            if client.get_transport() and client.get_transport().is_active():
                return client

        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        key_path = server_cfg.get("key_path")
        password = server_cfg.get("password")

        if key_path:
            client.connect(
                hostname=server_cfg["host"],
                port=server_cfg.get("port", 22),
                username=server_cfg["user"],
                key_filename=os.path.expanduser(key_path),
            )
        elif password:
            client.connect(
                hostname=server_cfg["host"],
                port=server_cfg.get("port", 22),
                username=server_cfg["user"],
                password=password,
            )
        else:
            pw = getpass.getpass(f"SSH password for {server_cfg['user']}@{server_cfg['host']}: ")
            client.connect(
                hostname=server_cfg["host"],
                port=server_cfg.get("port", 22),
                username=server_cfg["user"],
                password=pw,
            )

        self._clients[env] = client
        return client

    def close_all(self):
        for client in self._clients.values():
            client.close()
        self._clients.clear()

pool = ConnectionPool()
