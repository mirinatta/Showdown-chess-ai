# Showdown Chess AI

Showdown is a Python-based chess engine with a graphical interface powered by Tkinter and a neural network built with PyTorch.

It uses Monte Carlo Tree Search (MCTS) to search for moves and evaluate chess positions.

## Features

- Graphical chess interface.
- Neural network-based move selection.
- Monte Carlo Tree Search (MCTS).
- Four thinking levels: Easy, Medium, Strong, and Maximum.
- Play as White or Black.
- Move history.
- Undo functionality.
- Board square highlighting.
- Arrow drawing for analyzing positions.
- CPU support.

## Requirements

- Python 3.
- Git.
- PyTorch.
- NumPy.
- python-chess.
- Tkinter.

A compatible trained model checkpoint (`.pt` or `.pth`) is also required.

---

# Installation on Linux

### 1. Install system dependencies

On Debian, Ubuntu, or Kali Linux:

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-tk
```

If you are already logged in as root, you can run the commands without `sudo`.

### 2. Download the repository

```bash
git clone https://github.com/mirinatta/Showdown-chess-ai.git
cd Showdown-chess-ai
```

If you have already downloaded the repository, simply enter its directory.

### 3. Create a Python virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Python dependencies

```bash
python -m pip install --upgrade pip
python -m pip install numpy python-chess
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
```

This installs the CPU version of PyTorch.

### 5. Launch the AI

Run the following commands from the repository directory:

```bash
MODEL=$(find . \( -path './.venv' -o -path './.git' \) -prune -o -type f \( -iname '*.pt' -o -iname '*.pth' \) -print -quit)

if [ -z "$MODEL" ]; then
    echo "ERROR: No model checkpoint found."
    echo "Place a compatible .pt or .pth model inside the models directory."
    exit 1
fi

python source/main.py "$MODEL"
```

The graphical chess interface should open.

---

# Installation on Windows

### 1. Install prerequisites

Install:

- Python 3: https://www.python.org/downloads/
- Git: https://git-scm.com/downloads

Make sure Python's Tcl/Tk support is installed.

### 2. Open PowerShell

Download the repository:

```powershell
git clone https://github.com/mirinatta/Showdown-chess-ai.git
cd Showdown-chess-ai
```

### 3. Create a virtual environment

```powershell
py -3 -m venv .venv
```

### 4. Install dependencies

```powershell
& .\.venv\Scripts\python.exe -m pip install --upgrade pip

& .\.venv\Scripts\python.exe -m pip install numpy python-chess

& .\.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
```

### 5. Launch the AI

Run:

```powershell
$model = Get-ChildItem -Path . -Recurse -File |
    Where-Object {
        ($_.Extension -ieq ".pt" -or $_.Extension -ieq ".pth") -and
        $_.FullName -notmatch '[\\/](\.venv|\.git)[\\/]'
    } |
    Select-Object -First 1

if ($null -eq $model) {
    Write-Error "No compatible model checkpoint found. Put a .pt or .pth file inside models."
    exit 1
}

& .\.venv\Scripts\python.exe .\source\main.py "$($model.FullName)"
```

The Showdown graphical interface should now start.

---

# How to Play

### Choose Your Side

- **New game (White):** Play as White against the AI.
- **New game (Black):** Play as Black against the AI.
- **Undo move:** Undo the previous move.

### AI Strength

| Level | Description |
|---|---|
| Easy | Short thinking time |
| Medium | Normal thinking time |
| Strong | Longer thinking time |
| Maximum | Longest thinking time |

### Board Controls

- Left-click a piece to select it.
- Left-click a highlighted square to move.
- Right-click a square to highlight it.
- Right-click and drag to draw an arrow.

### Troubleshooting

**1. Model checkpoint not found**

Make sure a compatible `.pt` or `.pth` model checkpoint exists in the `models` directory.

**2. ModuleNotFoundError**

Install the missing Python package in your virtual environment.

**3. Tkinter error on Linux**

Install Tkinter:

```bash
sudo apt install python3-tk
```

**4. PyTorch installation problems**

Check the official installation guide:

https://pytorch.org/get-started/locally/

**5. Slow AI performance**

Try Easy or Medium instead of Maximum.

---

# License and Contributions

Contributions, bug reports, and suggestions are welcome.

Project repository:

https://github.com/mirinatta/Showdown-chess-ai
