import click
from nomad.config import Config
from nomad.sync import SyncManager
from nomad.ssh import SSHManager
from nomad.docker import DockerManager
from nomad.pool import pool
from nomad.logger import setup_logger

config = Config()
syncer = SyncManager(config)
ssh = SSHManager(config)
docker_mgr = DockerManager(config, ssh)
logger = setup_logger()

@click.group()
def cli():
    """Nomad: Lightweight SSH & Sync Tool"""
    pass

@cli.command()
@click.argument("project")
@click.option("--env", default="test", help="Target environment (test/prod)")
def sync(project, env):
    """Sync project code to remote server"""
    logger.info(f"Command: sync {project} @ {env}")
    syncer.run(project, env)

@cli.command()
@click.argument("project")
@click.option("--env", default="test", help="Target environment (test/prod)")
def diff(project, env):
    """Show files that will be synced (dry-run)"""
    logger.info(f"Command: diff {project} @ {env}")
    syncer.diff(project, env)

@cli.command()
@click.argument("env")
@click.argument("cmd")
def exec(env, cmd):
    """Execute command on remote server"""
    logger.info(f"Command: exec @ {env} | {cmd}")
    out, err = ssh.exec(env, cmd)
    if out: click.echo(out)
    if err: click.echo(err, err=True)

@cli.group()
def docker():
    """Docker Compose operations"""
    pass

@docker.command()
@click.argument("project")
@click.option("--env", default="test")
def up(project, env):
    """docker compose up -d"""
    logger.info(f"Command: docker up {project} @ {env}")
    syncer.run(project, env)
    docker_mgr.run(project, env, "up")

@docker.command()
@click.argument("project")
@click.option("--env", default="test")
def down(project, env):
    """docker compose down"""
    logger.info(f"Command: docker down {project} @ {env}")
    docker_mgr.run(project, env, "down")

@docker.command()
@click.argument("project")
@click.option("--env", default="test")
def restart(project, env):
    """docker compose restart"""
    logger.info(f"Command: docker restart {project} @ {env}")
    docker_mgr.run(project, env, "restart")

@docker.command()
@click.argument("project")
@click.option("--env", default="test")
def ps(project, env):
    """docker compose ps"""
    logger.info(f"Command: docker ps {project} @ {env}")
    docker_mgr.run(project, env, "ps")

@docker.command()
@click.argument("project")
@click.option("--env", default="test")
def logs(project, env):
    """docker compose logs -f"""
    logger.info(f"Command: docker logs {project} @ {env}")
    docker_mgr.run(project, env, "logs")

@cli.command()
@click.argument("env")
def shell(env):
    """Open interactive SSH shell"""
    logger.info(f"Command: shell @ {env}")
    click.echo(f"🔗 Connecting to {env}...")
    ssh.exec_interactive(env, "bash")

if __name__ == "__main__":
    cli()
