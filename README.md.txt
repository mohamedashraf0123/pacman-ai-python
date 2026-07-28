# 👾 Neon Pac-Man: AI-Driven Agent & Pathfinding

A modern, neon-themed implementation of the classic Pac-Man game built in **Python** using **Pygame**. The game demonstrates practical AI search algorithms, including **Dijkstra's Algorithm** for real-time ghost pathfinding and **Minimax Algorithm** with Alpha-Beta pruning for autonomous Pac-Man decision-making.

---

## 🚀 Features

- **Autonomous Auto-Pilot Mode:** Press `SPACE` to let the Minimax AI take control of Pac-Man to evaluate ghost positions and optimize coin collection.
- **Intelligent Ghost Pursuit:** Ghosts calculate optimal shortest paths in real-time toward Pac-Man using **Dijkstra's Algorithm**.
- **Dynamic Particle Effects & Animations:** Neon styling with particle systems for collisions and power-up pulsing timers.

---

## 🧠 Algorithms Implemented

| Algorithm | Role in Game |
| :--- | :--- |
| **Dijkstra's Algorithm** | Used by Ghost entities to search the shortest grid path directly to Pac-Man's target cell. |
| **Minimax Engine** | Evaluates local moves for Pac-Man up to depth-4, factoring ghost proximity and distance to the nearest dot. |

---

## 🛠️ Installation & Controls

1. **Clone Repository:**
git clone https://github.com/YOUR_USERNAME/pacman-ai-python.git
cd pacman-ai-python
pip install -r requirements.txt
python main.py