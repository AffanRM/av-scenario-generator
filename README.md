# Neuro-Symbolic Scenario Generator for Autonomous Vehicles

---

## Overview
This project implements a **Neuro-Symbolic Architecture** for generating physical test scenarios for Autonomous Vehicle (AV) simulation.

It bridges the gap between **Generative AI (Semantic Understanding)** and **Computational Geometry (Physical Validation)**. The system translates natural language descriptions (e.g., *"Create a cut-in scenario on a curved road"*) into mathematically rigorous, constraint-satisfied simulation files.

---

## Key Capabilities

- **Spatial Reasoning Engine:** Decouples semantic intent from geometric execution using a custom **Frenet Frame ($s, d$)** → Cartesian ($x, y$) transformation pipeline.  
- **Zero-Hallucination Architecture:** Uses schema-grounded JSON generation with **Llama 3.2** to ensure 100% syntax compliance.  
- **Map Topology Awareness:** Supports dynamic road geometries (Straight vs. Curved/Clothoid approximations) without retraining the LLM.  
- **Physics-Based Validation:** Implements the **Separating Axis Theorem (SAT)** via `Shapely` to mathematically verify collisions and safety gaps.

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| Core Logic | Python |
| LLM Engine | Llama 3.2 (via Ollama) |
| Geometry & Physics | Shapely, NumPy |
| Visualization | Matplotlib |

---

## Architecture

The system follows a two-stage **Brain–Body Architecture**:

### 1. The Brain (Semantic Layer)
- **Input:** Natural Language (e.g., *"Rear-end collision"*)  
- **Model:** Llama 3.2 (3B)  
- **Output:** Structured JSON coordinates in the Frenet Frame ($s, d$)

### 2. The Body (Geometric Layer)
- **Input:** JSON Data  
- **Process:** Maps ($s, d$) coordinates onto road topology (curved or straight)  
- **Validation:** Checks kinematic feasibility and collisions  
- **Output:** Matplotlib visualization + Safety Report  

---

## Gallery

### 1️⃣ Rear-End Collision (Curved Road)
*The system correctly calculates heading change along the arc and detects the collision.*

![Rear End Collision](images/rear_end_crash.png)

### 2️⃣ Side-by-Side Driving
*The system maintains a constant lateral gap ($d$) despite the changing global heading.*

![Side by Side](images/side_by_side.png)

---

## How to Run

### Prerequisites

1. Install **Ollama** and pull the model:

```bash
ollama run llama3.2
```

2. Clone this repository:

```bash
git clone https://github.com/AffanRM/av-scenario-generator.git
cd av-scenario-generator
```

---

### Installation

```bash
pip install -r requirements.txt
```

---

### Usage

Run the main script:

```bash
python main.py
```

The script will generate scenarios based on predefined prompts and visualize them.

---

## Why Frenet Frames?

To ensure the LLM generates valid coordinates, the **Map Logic** is decoupled from the **Scenario Logic**.

| Cartesian (x, y) | Frenet (s, d) |
|------------------|---------------|
| Hard for LLMs to predict on curves (requires trigonometry) | Easy for LLMs (Linear logic) |
| Geometry-dependent | Geometry-independent |
| Poor generalization | Works on any road type |

**Key intuition:**
- $d = 0$ → center of the lane  
- $s$ → progress along the road  

This allows the same scenario description (*"Drive in left lane"*) to work on **any road geometry** — Straight, Turn, or S-Curve.

---

## Future Work

- Support for multi-lane intersections  
- Integration with OpenDRIVE / Lanelet2 maps  
- Trajectory-level temporal reasoning  
- Real-time simulator integration (CARLA / LGSVL)