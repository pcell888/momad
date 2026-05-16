# Nomad 🐫

Lightweight SSH client & code sync tool for developers.

## Features

- **🔄 Connection Pool**: Reuses SSH connections for faster repeated commands.
- **👀 Sync Diff**: Preview changes before syncing with `nomad diff`.
- **🐳 Docker Templates**: Preset commands for `up`, `down`, `restart`, `ps`, `logs`.
- **📜 Logging**: All operations are logged to `~/.nomad/logs/nomad.log`.
- **💻 Interactive Shell**: Drop into a remote shell instantly with `nomad shell`.
- **🚀 Fast Sync**: Uses `rsync` for efficient incremental updates.

## Setup

1. **Create and activate virtual environment** (Recommended):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -e .
   ```

3. **Configure**:
   Edit `config.yaml` with your server details and project paths.

## Usage

### Sync & Diff
```bash
# Preview changes
nomad diff A --env test

# Sync code
nomad sync A --env test
```

### Docker Operations
```bash
# Sync + Up
nomad docker up A --env prod

# Restart
nomad docker restart A --env test

# Stream logs
nomad docker logs A --env test

# Check status
nomad docker ps A --env test
```

### Remote Access
```bash
# Run arbitrary command
nomad exec test "docker ps"

# Interactive shell
nomad shell prod
```

## Config Structure
...
```

## Tips

- **Activation**: Remember to run `source .venv/bin/activate` before using `nomad`.
- **Logs**: Check `~/.nomad/logs/nomad.log` for operation history.
