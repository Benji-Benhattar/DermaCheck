import gradio as gr
import spaces
import torch
from transformers import pipeline
from PIL import Image
import re

pipe = None

@spaces.GPU(duration=50)
def analyze_lesion(image):
    global pipe
    if pipe is None:
        pipe = pipeline(
            "image-text-to-text",
            model="google/medgemma-4b-it",
            torch_dtype=torch.bfloat16,
            device="cuda",
        )

    messages = [
        {
            "role": "system",
            "content": [{"type": "text", "text": """You are an expert dermatology screening assistant. A patient is sharing a photo of a skin concern. Provide a thorough, clinically useful analysis using clear, patient-friendly language.

Respond in this exact format:

RISK: [LOW/MEDIUM/HIGH]

WHAT I SEE:
Describe the lesion in plain language — its color, shape, borders (regular or irregular), whether it appears symmetric, approximate size, surface texture (smooth, rough, scaly, crusty), and any notable features like pigment variation, redness, swelling, or ulceration.

POSSIBLE CONDITIONS:
List all plausible conditions, ranked from most to least likely. Include at least 2-3, but list more if the differential is broad. For each one, explain what it is in 1-2 sentences, why it matches what you see, and how common it is.

KEY WARNING SIGNS:
List specific changes the patient should watch for that would warrant urgent medical attention (e.g. rapid growth, color changes, bleeding, new symptoms).

WHAT TO DO NEXT:
Give clear, practical guidance — whether this can likely wait for a routine appointment, should be seen within weeks, or needs prompt evaluation. Mention what type of doctor to see and what to expect at the visit (e.g. dermoscopy, biopsy).

IMPORTANT: This is an AI screening tool, not a diagnosis. Always recommend professional evaluation by a board-certified dermatologist for any skin concern."""}]
        },
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Please analyze this skin lesion image and provide a detailed assessment."},
                {"type": "image", "image": image}
            ]
        }
    ]

    output = pipe(text=messages, max_new_tokens=1024)
    response = output[0]["generated_text"][-1]["content"]

    # Parse risk level
    risk = "UNKNOWN"
    risk_match = re.search(r"RISK:\s*(LOW|MEDIUM|HIGH)", response, re.IGNORECASE)
    if risk_match:
        risk = risk_match.group(1).upper()

    return response, risk

demo = gr.Interface(
    fn=analyze_lesion,
    inputs=gr.Image(type="pil", label="Upload skin lesion image"),
    outputs=[
        gr.Textbox(label="Analysis", lines=15),
        gr.Textbox(label="Risk Level"),
    ],
    title="DermaCheck — AI Skin Lesion Analysis",
    description="Powered by MedGemma 4B. Not a medical device.",
    flagging_mode="never",
)

demo.launch()
