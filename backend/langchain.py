
import os

from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    api_key=os.getenv('FEATHERLESS_API_KEY'),
    base_url="https://api.featherless.ai/v1",
    model="google/gemma-3-27b-it",
)

messages = [
    (
        "system",
        "Your directive is to analyze photos of various foods and categorize them into the following groups: proteins, grains and carbs, fruits&veggies, soups&stews. If a food does not fit any of these categeories, categorize it as rejected. Inedible ingredients are rejected. Then, you will list each filename a including its extension (comma, no space) its category and then ended by '|'. for example, BeanSoup.png,soups&stews|apple.jpg,fruits&veggies|",
    ),
    (
        "human",
        ""
    ),
]
ai_msg = llm.invoke(messages)
for chunk in llm.stream(messages):
    print(chunk.content, end="|", flush=True)




    from langchain_core.tools import tool
import shutil
import os

@tool
def move_file(source_path: str, destination_folder: str):
    """
    Moves a file from a source path to a specific destination folder.
    Use this when the user wants to organize or relocate a file.
    """
    try:
        # Create folder if it doesn't exist
        os.makedirs(destination_folder, exist_ok=True)
        
        # Move the file
        filename = os.path.basename(source_path)
        dest_path = os.path.join(destination_folder, filename)
        shutil.move(source_path, dest_path)
        
        return f"Successfully moved {filename} to {destination_folder}"
    except Exception as e:
        return f"Error: {str(e)}"