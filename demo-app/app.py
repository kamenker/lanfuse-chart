import os
import sys

required_env_vars = ["LANGFUSE_SECRET_KEY", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_HOST", "GOOGLE_API_KEY"]
missing_vars = [var for var in required_env_vars if not os.environ.get(var)]

if missing_vars:
    print(f"Error: Missing the following environment variables: {', '.join(missing_vars)}")
    sys.exit(1)

# Must be set before importing langfuse
os.environ["LANGFUSE_BASEURL"] = os.environ["LANGFUSE_HOST"]

from google import genai
from langfuse import observe, get_client

langfuse = get_client()
client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

@observe()
def generate_character(topic: str):
    print(f"Generating a character for the topic: {topic}...")
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite-preview",
        contents=f"You are a creative writer. Give me a name and a short 1-sentence backstory for a character.\nTopic: {topic}",
    )
    return response.text

@observe()
def write_story(topic: str, character: str):
    print("Writing a short story...")
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite-preview",
        contents=f"Write a 3-sentence story using the provided character and topic.\nTopic: {topic}\nCharacter Info: {character}",
    )
    return response.text

@observe()
def main_trace(topic: str):
    print("\n--- Starting LLM workflow ---")
    character = generate_character(topic)
    story = write_story(topic, character)
    print("\n=== FINAL STORY ===")
    print(story)
    print("===================\n")
    return story

if __name__ == "__main__":
    print("Welcome to the Langfuse Demo!")
    user_topic = input("Enter a topic (e.g. 'Space Exploration', 'Ancient Magic'): ")

    if user_topic.strip():
        main_trace(user_topic)
        print("\nFlushing tracing data to your Langfuse server...")
        langfuse.flush()
        print("Done! You can now check the 'Traces' tab in your Langfuse UI ✨")
    else:
        print("No topic provided. Exiting.")
