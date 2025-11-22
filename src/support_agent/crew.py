"""Crew orchestration for AI Customer Support Agent"""

import os
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai import LLM
from tools.datetime_tool import DateTimeTool
from tools.sql_tool import SQLTool
from tools.perplexity_tool import PerplexityTool
from tools.report_tool import ReportTool


@CrewBase
class SupportAgentCrew:
    """AI Customer Support Agent Crew"""
    
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'
    
    def __init__(self):
        """Initialize the crew with LLM."""
        # Option 1: Gemini 2.5 Flash (Best for agents - but can have rate limits)
        # self.llm = LLM(
        #     model="gemini/gemini-2.5-flash",
        #     api_key=os.getenv("GEMINI_API_KEY"),
        #     temperature=0.7
        # )
        
        # Option 2: OpenAI GPT-4o-mini (Most reliable, needs OPENAI_API_KEY in .env)
        self.llm = LLM(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY"),
            temperature=0.7
        )
        
        # Option 3: Grok (Needs XAI_API_KEY in .env)
        # self.llm = LLM(
        #     model="xai/grok-beta",
        #     api_key=os.getenv("XAI_API_KEY"),
        #     temperature=0.7
        # )
        
        # Initialize tools
        self.datetime_tool = DateTimeTool()
        self.sql_tool = SQLTool()
        self.perplexity_tool = PerplexityTool()
        self.report_tool = ReportTool()
    
    @agent
    def customer_support_agent(self) -> Agent:
        """Create the customer support agent."""
        return Agent(
            config=self.agents_config['customer_support_agent'],
            llm=self.llm,
            tools=[
                self.datetime_tool,
                self.sql_tool,
                self.perplexity_tool,
                self.report_tool
            ],
            verbose=False
        )
    
    @task
    def handle_admin_query(self) -> Task:
        """Create task for handling admin queries about customers."""
        return Task(
            config=self.tasks_config['handle_admin_query']
        )
    
    @task
    def update_information(self) -> Task:
        """Create task for updating information."""
        return Task(
            config=self.tasks_config['update_information']
        )
    
    @task
    def generate_summary_report(self) -> Task:
        """Create task for generating summary reports."""
        return Task(
            config=self.tasks_config['generate_summary_report']
        )
    
    @crew
    def crew(self) -> Crew:
        """Create the crew with only the main query handling task by default."""
        return Crew(
            agents=self.agents,
            tasks=[self.handle_admin_query()],  # Only run the main query task
            process=Process.sequential,
            memory=False,
            verbose=False
        )
