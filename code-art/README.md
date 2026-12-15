# ✨ code-art

## ✨ Gallery

Each preview is an endlessly looping GIF. Click one to open its still screenshot.

<table>
  <tr>
    <td align="center"><strong>Orbital</strong></td>
    <td align="center"><strong>Jellyfish</strong></td>
    <td align="center"><strong>Galaxy</strong></td>
  </tr>
  <tr>
    <td><a href="assets/orbital.png"><img src="assets/orbital.gif" alt="Animated blue ASCII orbital scene" width="300"></a></td>
    <td><a href="assets/jellyfish.png"><img src="assets/jellyfish.gif" alt="Animated glowing ASCII jellyfish with trailing tentacles" width="300"></a></td>
    <td><a href="assets/galaxy.png"><img src="assets/galaxy.gif" alt="Animated colorful spiral galaxy rendered in ASCII" width="300"></a></td>
  </tr>
</table>

An evolving collection of original animated ASCII art made with Python, NumPy, and Pygame. Each piece turns procedural shapes into glowing characters and color.

## 🚀 Installation

1. Install **Python 3.10 or newer**.

2. Open a terminal at the repository root and enter the project folder:

   ```bash
   cd code-art
   ```

3. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

4. Activate it:

   **macOS / Linux**

   ```bash
   source .venv/bin/activate
   ```

   **Windows PowerShell**

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

5. Install the project dependencies:

   ```bash
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

## 🎨 Run an artwork

Run one of these from inside `code-art`:

```bash
python 01_orbital/orbital.py
python 02_jellyfish/jellyfish.py
python 03_galaxy/galaxy.py
```

## ⌨️ Controls

| Key | Action |
| --- | --- |
| `Space` | Restart the animation |
| `Esc` | Quit |

## 📁 Project layout

```text
code-art/
├── 01_orbital/
├── 02_jellyfish/
├── 03_galaxy/
└── assets/       # README preview screenshots
```
