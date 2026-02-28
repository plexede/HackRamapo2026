import os
import base64
import io
from PIL import Image
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

# --- SETUP ---
INPUT_FOLDER = "./database/food_photos/"
ALLOWED_CATEGORIES = ["proteins", "grains&carbs", "fruits&veggies", "soups&stews"]

llm = ChatOpenAI(
    api_key=os.getenv('FEATHERLESS_API_KEY'),
    base_url="https://api.featherless.ai/v1",
    model="google/gemma-3-27b-it"
)

def process_and_encode_image(path, max_size=(1024, 1024)):
    """Standardizes image for the AI."""
    with Image.open(path) as img:
        img = img.convert("RGB")
        img.thumbnail(max_size)
        buffered = io.BytesIO()
        img.save(buffered, format="JPEG", quality=85)
        return base64.b64encode(buffered.getvalue()).decode('utf-8')

# --- STEP 1: SCAN THE PANTRY ---
pantry_inventory = []
print(f"🔍 Scanning pantry in {INPUT_FOLDER}...")

for filename in os.listdir(INPUT_FOLDER):
    if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        file_path = os.path.join(INPUT_FOLDER, filename)
        
        try:
            img_b64 = process_and_encode_image(file_path)
            
            # Simple identification prompt
            messages = [
                SystemMessage(content="Identify the food in this image. Be concise (1-3 words)."),
                HumanMessage(content=[
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
                ])
            ]
            
            item_name = llm.invoke(messages).content.strip()
            pantry_inventory.append(item_name)
            print(f"📦 Found: {item_name}")

        except Exception as e:
            print(f"⚠️ Could not read {filename}: {e}")

# --- STEP 2: GENERATE THE MEAL ---
if pantry_inventory:
    print("\n👨‍🍳 Chef Gemma is thinking...")
    
    inventory_str = ", ".join(pantry_inventory)
    
    meal_prompt = [
        SystemMessage(content="You are a professional chef. Create a creative, delicious meal using ONLY the ingredients provided. Include a Name, a brief Description, and a 3-step Recipe."),
        HumanMessage(content=f"Here is what I have in my pantry: {inventory_str}. What can I make?")
    ]
    
    recipe_response = llm.invoke(meal_prompt).content
    
    print("\n--- YOUR SUGGESTED MEAL ---")
    print(recipe_response)
    print("----------------------------")
else:
    print("❌ No food items detected in the folder.")