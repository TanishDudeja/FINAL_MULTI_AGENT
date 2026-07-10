import os
from dotenv import load_dotenv
from crewai import Crew, Process

from agents import create_market_researcher, create_content_writer
from tasks import create_research_task, create_writing_task

def main():
    # Load environment variables
    load_dotenv()
    
    if not os.getenv("GEMINI_API_KEY"):
        print("WARNING: GEMINI_API_KEY is not set correctly in your .env file.")
        print("Please ensure your API key is set to run the agents.")
        # Continue anyway so the user can see the flow until it fails on the API call
    
    print("Welcome to the Multi-Agent Business Automation System!")
    topic = input("Enter a topic for the agents to research and write about (e.g., 'Artificial Intelligence in Healthcare'): ")
    
    if not topic.strip():
        topic = "The future of remote work"
        print(f"No topic provided. Defaulting to: {topic}")
    
    print(f"\nSetting up crew to research and write about: {topic}...\n")
    
    # Instantiate agents
    researcher = create_market_researcher()
    writer = create_content_writer()
    
    # Instantiate tasks
    research_task = create_research_task(researcher, topic)
    writing_task = create_writing_task(writer, topic)
    
    # Form the crew
    crew = Crew(
        agents=[researcher, writer],
        tasks=[research_task, writing_task],
        process=Process.sequential, # Tasks will be executed one after another
        verbose=True
    )
    
    print("\nStarting the multi-agent execution process...\n")
    
    # Kick off the execution
    try:
        result = crew.kickoff()
        
        print("\n================================================")
        print("                   FINAL RESULT                   ")
        print("================================================\n")
        print(result)
        
        # Save the result to a file
        with open("final_output.md", "w", encoding="utf-8") as f:
            f.write(str(result))
        print("\nResult has been saved to 'final_output.md'.")
        
    except Exception as e:
        print(f"\nAn error occurred during execution: {e}")
        print("This is often due to an invalid or missing API key. Please check your .env file.")

if __name__ == "__main__":
    main()
