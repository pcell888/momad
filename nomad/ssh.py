import os
import subprocess
from nomad.pool import pool

class SSHManager:
    def __init__(self, config):
        self.config = config

    def _get_server(self, env):
        return self.config.get_server(env)

    def exec(self, env, cmd):
        server = self._get_server(env)
        client = pool.get(env, server)
        stdin, stdout, stderr = client.exec_command(cmd)
        out = stdout.read().decode()
        err = stderr.read().decode()
        return out, err

    def exec_interactive(self, env, cmd):
        server = self._get_server(env)
        port = server.get("port", 22)
        key_path = server.get("key_path")
        password = server.get("password")

        if key_path:
            key = os.path.expanduser(key_path)
            ssh_cmd = (
                f"ssh -i {key} -p {port} "
                f"-o StrictHostKeyChecking=accept-new "
                f"{server['user']}@{server['host']} '{cmd}'"
            )
        elif password:
            ssh_cmd = (
                f"sshpass -p '{password}' ssh -p {port} "
                f"-o StrictHostKeyChecking=accept-new "
                f"{server['user']}@{server['host']} '{cmd}'"
            )
        else:
            ssh_cmd = (
                f"ssh -p {port} "
                f"-o StrictHostKeyChecking=accept-new "
                f"{server['user']}@{server['host']} '{cmd}'"
            )

        subprocess.run(ssh_cmd, shell=True)
