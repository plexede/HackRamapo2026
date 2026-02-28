import os
import base64
import shutil
import io
from PIL import Image
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

# --- SETUP ---
# Adjust these paths to your local environment
INPUT_FOLDER = "./database/food_photos/"
BASE_OUTPUT = "./database/sorted_pantry/"
ALLOWED_CATEGORIES = ["proteins", "grains&carbs", "fruits&veggies", "soups&stews"]

# Initialize LLM
llm = ChatOpenAI(
    api_key=os.getenv('FEATHERLESS_API_KEY'),
    base_url="https://api.featherless.ai/v1",
    model="google/gemma-3-27b-it"
)

def process_and_encode_image(path, max_size=(1024, 1024)):
    """Resizes image and returns base64 string to prevent payload errors."""
    with Image.open(path) as img:
        # Convert to RGB (removes Alpha channel from PNGs which can cause issues)
        img = img.convert("RGB")
        # Resize while maintaining aspect ratio
        img.thumbnail(max_size)
        
        # Save to byte buffer
        buffered = io.BytesIO()
        img.save(buffered, format="JPEG", quality=85)
        return base64.b64encode(buffered.getvalue()).decode('utf-8')

# Ensure output base directory exists
os.makedirs(BASE_OUTPUT, exist_ok=True)

# --- PROCESSING ---
print(f"🚀 Starting food classification in {INPUT_FOLDER}...")

for filename in os.listdir(INPUT_FOLDER):
    if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
        file_path = os.path.join(INPUT_FOLDER, filename)
        
        try:
            # 1. Prepare the multimodal prompt
            system_content = (
                "You are a food classification expert. Categorize the image into EXACTLY one "
                f"of these groups: {', '.join(ALLOWED_CATEGORIES)}. "
                "Reply with ONLY the category name. "
                "If the item is inedible, not food, or doesn't fit, reply with 'rejected'."
            )
            
            # Process image to ensure compatibility
            img_b64 = process_and_encode_image(file_path)
            
            messages = [
                SystemMessage(content=system_content),
                HumanMessage(content=[
                    {"type": "text", "text": "Identify this food category:"},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
                ])
            ]

            # 2. Get AI Decision
            raw_response = llm.invoke(messages).content.strip().lower()
            
            # Clean up potential punctuation (e.g., "Proteins." -> "proteins")
            clean_category = "".join(filter(str.isalnum, raw_response.split('&')[0])) 
            # Re-check against allowed list
            final_folder = "rejected"
            for cat in ALLOWED_CATEGORIES:
                if cat in raw_response:
                    final_folder = cat
                    break

            # 3. Move File
            # We replace '&' with '_' for folder names to avoid shell pathing issues
            folder_name = final_folder.replace("&", "_and_")
            target_dir = os.path.join(BASE_OUTPUT, folder_name)
            os.makedirs(target_dir, exist_ok=True)
            
            shutil.move(file_path, os.path.join(target_dir, filename))
            print(f"✅ {filename} -> {final_folder}")

        except Exception as e:
            print(f"❌ Error processing {filename}: {e}")

print("\n✨ Sorting complete.")