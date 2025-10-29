import streamlit as st
import gradio as gr
from PIL import Image, ImageDraw
import random

def simulate(pH, H2O2, creatine, imidazole):
    # Stress and buffer effect
    stress = ((7.4 - pH) * (H2O2 / 100)) * 10
    buffer_effect = creatine * 0.5 + imidazole * 0.6
    adjusted_stress = max(0, stress - buffer_effect)

    # Viability drops sigmoidally
    viability = 100 / (1 + 0.1 * adjusted_stress**1.5)
    viability = max(0, min(100, viability))

    # ROS and CD69
    ROS = max(0, 100 + adjusted_stress)
    CD69 = max(0, min(100, 90 - adjusted_stress + buffer_effect))

    # Create image
    img = Image.new("RGB", (300, 300), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Background color (acidic = redder)
    bg_red = int(255 - (7.4 - pH) * 100)
    bg_green = int(255 - (7.4 - pH) * 50)
    bg_blue = int(255 - (7.4 - pH) * 30)
    img.paste((bg_red, bg_green, bg_blue), [0, 0, img.size[0], img.size[1]])

    # Cell color (green = viable, red = stressed)
    cell_color = (
        int(255 - viability * 2.5),
        int(viability * 2.5),
        100
    )
    draw.ellipse((75, 75, 225, 225), fill=cell_color, outline="black")

    # ROS particles
    ros_count = int(ROS / 10)
    for _ in range(ros_count):
        x = random.randint(0, 300)
        y = random.randint(0, 300)
        draw.ellipse((x, y, x+2, y+2), fill="red")

    # CD69 markers
    if CD69 > 70:
        for i in range(8):
            angle = i * 45
            radius = 80
            cx = 150 + radius * random.uniform(0.9, 1.1) * random.choice([-1, 1])
            cy = 150 + radius * random.uniform(0.9, 1.1) * random.choice([-1, 1])
            draw.ellipse((cx, cy, cx+5, cy+5), fill="green")

    return img, f"{viability:.2f}%", f"{ROS:.2f}", f"{CD69:.2f}%"

demo = gr.Interface(
    fn=simulate,
    inputs=[
        gr.Slider(6.0, 7.4, value=6.5, label="pH"),
        gr.Slider(100, 300, value=200, label="H₂O₂ (µM)"),
        gr.Slider(0, 10, value=5, label="Creatine (mM)"),
        gr.Slider(0, 10, value=5, label="Imidazole (mM)")
    ],
    outputs=[
        gr.Image(type="pil", label="Jurkat Cell Visualization"),
        gr.Textbox(label="Viability (%)"),
        gr.Textbox(label="ROS (RFU)"),
        gr.Textbox(label="CD69 Activation (%)")
    ],
    title="Jurkat T-Cell Stress Simulation",
    description="Explore how pH, H₂O₂, and buffers affect Jurkat cell health. Adjust sliders to simulate stress and rescue."
)

demo.launch()
