import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import imageio.v2 as imageio
import tempfile
import os
from datetime import datetime


# ---- STREAMLIT PAGE CONFIG ----
st.set_page_config(page_title="Peppered Moth Evolution", layout="centered", page_icon="🦋")
st.title("🦋 Peppered Moth Evolution Simulation")
st.caption("A simple model of natural selection and mutation over generations.")

# ---- SIDEBAR CONTROLS ----
st.sidebar.header("⚙️ Simulation Parameters")

population_size = st.sidebar.slider("Population Size", 50, 1000, 200, step=50)
n_generations = st.sidebar.slider("Number of Generations", 10, 300, 100, step=10)
mutation_rate = st.sidebar.slider("Mutation Rate", 0.0, 0.2, 0.01, step=0.01)
selection_strength = st.sidebar.slider("Selection Bias (favoring dark moths)", 0.1, 2.0, 1.5, step=0.1)
fps = st.sidebar.slider("Video FPS", 1, 20, 5)

run = st.button("🎬 Run Simulation")

# ---- CORE FUNCTIONS ----
def initialize_population(size):
    """Start with random mix of light and dark moths."""
    return np.random.choice(["light", "dark"], size=size).tolist()

def mutate(trait, rate):
    """Random mutation between light ↔ dark."""
    if np.random.rand() < rate:
        return "dark" if trait == "light" else "light"
    return trait

def next_generation(population, mutation_rate, selection_strength):
    """Reproduce with selection and mutation."""
    fitness = {"light": 1.0, "dark": selection_strength}
    weights = np.array([fitness[t] for t in population])
    probs = weights / weights.sum()
    new_pop = []
    for _ in population:
        parent = np.random.choice(population, p=probs)
        new_pop.append(mutate(parent, mutation_rate))
    return new_pop

def run_simulation(n_generations, pop_size, mutation_rate, selection_strength):
    """Run simulation and return population history."""
    history = []
    population = initialize_population(pop_size)
    for _ in range(n_generations):
        history.append(population.copy())
        population = next_generation(population, mutation_rate, selection_strength)
    return history

def generate_frames(history):
    """Generate and save frequency plots for each generation."""
    light_freq, dark_freq = [], []
    frame_paths = []

    temp_dir = tempfile.mkdtemp()
    for i, pop in enumerate(history):
        light_ratio = pop.count("light") / len(pop)
        dark_ratio = pop.count("dark") / len(pop)
        light_freq.append(light_ratio)
        dark_freq.append(dark_ratio)

        plt.figure(figsize=(6, 4))
        plt.plot(light_freq, label="Light Moths", color="goldenrod")
        plt.plot(dark_freq, label="Dark Moths", color="black")
        plt.xlabel("Generation")
        plt.ylabel("Frequency")
        plt.title(f"Generation {i + 1}")
        plt.ylim(0, 1)
        plt.legend(loc="best")
        frame_path = os.path.join(temp_dir, f"frame_{i:04d}.png")
        plt.savefig(frame_path, dpi=120)
        plt.close()
        frame_paths.append(frame_path)
    return frame_paths

def make_video(frame_paths, fps):
    """Compile frames into a video."""
    video_path = os.path.join(tempfile.gettempdir(), "peppered_moth_simulation.mp4")
    with imageio.get_writer(video_path, fps=fps) as writer:
        for path in frame_paths:
            writer.append_data(imageio.imread(path))
    return video_path

# ---- RUN SIMULATION ----
if run:
    with st.spinner("Running simulation..."):
        history = run_simulation(n_generations, population_size, mutation_rate, selection_strength)
        frames = generate_frames(history)
        video = make_video(frames, fps)

    st.success("✅ Simulation complete!")
    st.video(video)

    with open(video, "rb") as f:
        st.download_button("📥 Download Simulation Video", f, file_name="peppered_moth_simulation.mp4", mime="video/mp4")
