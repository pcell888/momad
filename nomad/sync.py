import os
import subprocess
import fnmatch
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from nomad.logger import setup_logger

logger = setup_logger()
console = Console()

class SyncManager:
    def __init__(self, config):
        self.config = config

    def _build_rsync_cmd(self, project_name, env, dry_run=False):
        proj = self.config.get_project(project_name, env)
        server = self.config.get_server(env)
        port = server.get("port", 22)
        excludes = " ".join([f"--exclude='{e}'" for e in proj["exclude"]])
        local = proj["local_path"]
        remote = f"{server['user']}@{server['host']}:{proj['remote_path']}"
        
        opts = "-avz --delete"
        if dry_run:
            opts += " --dry-run -i"
        
        key_path = server.get("key_path")
        password = server.get("password")

        if key_path:
            key = os.path.expanduser(key_path)
            ssh_opt = f"ssh -i {key} -p {port} -o StrictHostKeyChecking=accept-new"
            return f"rsync {opts} -e '{ssh_opt}' {excludes} {local}/ {remote}/"
        elif password:
            ssh_opt = f"ssh -p {port} -o StrictHostKeyChecking=accept-new"
            return f"sshpass -p '{password}' rsync {opts} -e '{ssh_opt}' {excludes} {local}/ {remote}/"
        else:
            ssh_opt = f"ssh -p {port} -o StrictHostKeyChecking=accept-new"
            return f"rsync {opts} -e '{ssh_opt}' {excludes} {local}/ {remote}/"

    def _is_excluded(self, rel_path, excludes):
        parts = Path(rel_path).parts
        for pattern in excludes:
            for part in parts:
                if fnmatch.fnmatch(part, pattern):
                    return True
            if fnmatch.fnmatch(rel_path, pattern):
                return True
        return False

    def _get_local_files(self, project_name, env):
        proj = self.config.get_project(project_name, env)
        local_path = Path(proj["local_path"])
        excludes = proj["exclude"]
        files = {}
        for f in local_path.rglob("*"):
            if f.is_file():
                rel = str(f.relative_to(local_path))
                if not self._is_excluded(rel, excludes):
                    files[rel] = f.stat().st_size
        return files

    def _get_remote_files(self, project_name, env):
        proj = self.config.get_project(project_name, env)
        server = self.config.get_server(env)
        port = server.get("port", 22)
        remote_path = proj["remote_path"]
        excludes = proj["exclude"]
        
        key_path = server.get("key_path")
        password = server.get("password")

        if key_path:
            key = os.path.expanduser(key_path)
            ssh_prefix = f"ssh -i {key} -p {port} -o StrictHostKeyChecking=accept-new"
        elif password:
            ssh_prefix = f"sshpass -p '{password}' ssh -p {port} -o StrictHostKeyChecking=accept-new"
        else:
            ssh_prefix = f"ssh -p {port} -o StrictHostKeyChecking=accept-new"
        
        # Use find -printf to get relative path and size
        cmd = (
            f"{ssh_prefix} "
            f"{server['user']}@{server['host']} "
            f"'find {remote_path} -type f -printf \"%P %s\\n\" 2>/dev/null'"
        )
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            console.print(f"[bold red]⚠️ Failed to fetch remote files:[/bold red] {result.stderr.strip()}")
            return {}
        
        files = {}
        for line in result.stdout.strip().splitlines():
            # Format: "relative/path size"
            parts = line.rsplit(" ", 1)
            if len(parts) == 2:
                rel, size_str = parts
                if not self._is_excluded(rel, excludes):
                    files[rel] = int(size_str)
        return files

    def diff(self, project_name, env):
        console.print(f"[bold blue]🔍 Checking diff for '{project_name}' on {env}...[/bold blue]")
        
        local_files = self._get_local_files(project_name, env)
        remote_files = self._get_remote_files(project_name, env)
        
        local_paths = set(local_files.keys())
        remote_paths = set(remote_files.keys())
        
        new_files = sorted(local_paths - remote_paths)
        deleted_files = sorted(remote_paths - local_paths)
        common_paths = local_paths & remote_paths
        
        modified_files = sorted([f for f in common_paths if local_files[f] != remote_files[f]])
        unchanged_count = len(common_paths) - len(modified_files)
        
        table = Table(
            title=f"Sync Preview: {project_name} → {env}",
            show_lines=True,
            box=None,
            padding=(0, 1),
        )
        table.add_column("Local", style="cyan", no_wrap=True)
        table.add_column("Remote", style="magenta", no_wrap=True)
        table.add_column("Status", justify="center", width=12)
        
        for f in new_files:
            table.add_row(f, "—", "[bold green]🆕 NEW[/bold green]")
            
        for f in modified_files:
            table.add_row(f, f, "[bold yellow]📝 MOD[/bold yellow]")
            
        for f in deleted_files:
            table.add_row("—", f, "[bold red]🗑️ DEL[/bold red]")
            
        if not (new_files or modified_files or deleted_files):
            console.print(Panel("✅ Everything is up to date.", title="Sync Status", border_style="green"))
            return
            
        console.print(table)
        if unchanged_count > 0:
            console.print(f"[dim]{unchanged_count} unchanged files hidden[/dim]")

    def run(self, project_name, env):
        cmd = self._build_rsync_cmd(project_name, env)
        console.print(f"[bold blue]🚀 Syncing '{project_name}' to {env}...[/bold blue]")
        logger.info(f"Sync start | {project_name} @ {env}")
        subprocess.run(cmd, shell=True, check=True)
        logger.info(f"Sync complete | {project_name} @ {env}")
        console.print("[bold green]✅ Sync complete.[/bold green]")
