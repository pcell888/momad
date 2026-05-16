from nomad.logger import setup_logger

logger = setup_logger()

DOCKER_TEMPLATES = {
    "up": "docker compose up -d",
    "down": "docker compose down",
    "restart": "docker compose restart",
    "ps": "docker compose ps",
    "logs": "docker compose logs -f",
    "pull": "docker compose pull",
    "build": "docker compose build",
}

class DockerManager:
    def __init__(self, config, ssh_manager):
        self.config = config
        self.ssh = ssh_manager

    def run(self, project_name, env, action):
        if action not in DOCKER_TEMPLATES:
            raise ValueError(f"Unknown action '{action}'. Available: {', '.join(DOCKER_TEMPLATES.keys())}")

        proj = self.config.get_project(project_name, env)
        cmd = f"cd {proj['remote_path']} && {DOCKER_TEMPLATES[action]}"
        
        logger.info(f"Docker {action} | {project_name} @ {env}")

        if action == "logs":
            print(f"📜 Streaming logs for '{project_name}' on {env}...")
            self.ssh.exec_interactive(env, cmd)
        else:
            print(f"🐳 Running '{action}' for '{project_name}' on {env}...")
            out, err = self.ssh.exec(env, cmd)
            if out: print(out)
            if err: print(err)
