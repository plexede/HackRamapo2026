import os
import base64
import shutil
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

# --- SETUP ---
INPUT_FOLDER = "./database/food_photos"
BASE_OUTPUT = "./database/sorted_pantry"
ALLOWED_CATEGORIES = ["proteins", "grains&carbs", "fruits&veggies", "soups&stews"]

llm = ChatOpenAI(
    api_key=os.getenv('FEATHERLESS_API_KEY'),
    base_url="https://api.featherless.ai/v1",
    model="google/gemma-3-27b-it"
)

def encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode('utf-8')

# --- PROCESSING ---
for filename in os.listdir(INPUT_FOLDER):
    if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        file_path = os.path.join(INPUT_FOLDER, filename)
        
        # 1. Prepare the multimodal prompt
        system_content = (
            "You are a food classification expert. Categorize the image into EXACTLY one "
            f"of these groups: {', '.join(ALLOWED_CATEGORIES)}. "
            "If the item is inedible, not food, or doesn't fit these groups, reply with 'rejected'."
        )
        
        img_b64 = encode_image(file_path)
        messages = [
            SystemMessage(content=system_content),
            HumanMessage(content=[
                {"type": "text", "text": "What category does this food belong to?"},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
            ])
        ]

        # 2. Get AI Decision
        response = llm.invoke(messages).content.strip().lower()
        
        # 3. Validation Logic
        # Ensure the AI didn't hallucinate a new category
        final_folder = response if response in ALLOWED_CATEGORIES else "rejected"
        
        # 4. Move File
        target_dir = os.path.join(BASE_OUTPUT, final_folder)
        os.makedirs(target_dir, exist_ok=True)
        shutil.move(file_path, os.path.join(target_dir, filename))
        
        print(f"✅ {filename} -> {final_folder}")