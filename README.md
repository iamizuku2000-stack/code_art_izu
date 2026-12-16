# ✨ CODE ART

> **Procedural worlds. Pure black canvas. Electric color.**

Original Python generative art, rendered in bold, high-contrast ASCII. Each scene takes cues from natural forms and physical motion: a lit planetary system, a drifting jellyfish, a spiral galaxy, and a lotus blooming above a lily pad.

## ✨ Gallery

Each preview is an endlessly looping GIF. Click one to open its still screenshot.

<table>
  <tr>
    <td align="center"><strong>Orbital</strong><br><sub>Twinkling stars and a two-pass planetary fly-through</sub></td>
    <td align="center"><strong>Jellyfish</strong><br><sub>A pulsing bell drifts with flowing tentacles</sub></td>
  </tr>
  <tr>
    <td><a href="assets/orbital.png"><img src="assets/orbital.gif" alt="Animated blue ASCII orbital scene" width="300"></a></td>
    <td><a href="assets/jellyfish.png"><img src="assets/jellyfish.gif" alt="Animated glowing ASCII jellyfish with trailing tentacles" width="300"></a></td>
  </tr>
  <tr>
    <td align="center"><strong>Galaxy</strong><br><sub>Three spiral arms rotate around a bright core</sub></td>
    <td align="center"><strong>Lotus</strong><br><sub>A bud grows, blooms, and rests on a lily pad</sub></td>
  </tr>
  <tr>
    <td><a href="assets/galaxy.png"><img src="assets/galaxy.gif" alt="Animated colorful spiral galaxy rendered in ASCII" width="300"></a></td>
    <td><a href="assets/lotus.png"><img src="assets/lotus.gif" alt="Growing pink lotus flower rendered in bright ASCII characters and numbers" width="300"></a></td>
  </tr>
</table>

The previews are looping captures from the live animations. Each scene uses slow, smooth 3D camera movement so you can see the subject from different sides. Orbit pulls away from the Sun, passes each numbered planet through two top-to-bottom camera sweeps, then keeps circling the full system without pausing. Pure-black backgrounds and crisp character shading keep the details clear.

## 🚀 Installation

1. Install **Python 3.10 or newer**.

2. Open a terminal at the repository root.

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

Run one of these from the repository root:

```bash
python 01_orbital/orbital.py
python 02_jellyfish/jellyfish.py
python 03_galaxy/galaxy.py
python 04_lotus/lotus.py
```

## ⌨️ Controls

| Key | Action |
| --- | --- |
| `Space` | Restart the animation |
| `Esc` | Quit |

## 📁 Project layout

```text
.
├── 01_orbital/
├── 02_jellyfish/
├── 03_galaxy/
├── 04_lotus/
├── assets/       # README preview screenshots
├── requirements.txt
└── README.md
```
