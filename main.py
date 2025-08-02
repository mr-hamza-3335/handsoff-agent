from agents import Agent, Runner, trace, function_tool
from connection import config
import asyncio
from dotenv import load_dotenv

load_dotenv()


@function_tool
async def current_weather():
    return "Sunny"

@function_tool
async def current_location():
    return "GH Sindh Karachi"


plant_agent = Agent(
    name='Plant Agent',
    instructions="You are a plant agent. Your task is to answer user queries related to plants.",
    tools=[current_location] 
)

medicine_agent = Agent(
    name="Medicine Agent",
    instructions="""You are a medicine agent. Your task is to answer user queries related to medicine.
If user asks for location, use the current_location tool.""",
    model="gpt3",
    tools=[current_location]
)

parent_agent = Agent(
    name="Parent Agent",
    instructions="""You are a parent agent. Your task is to
delegate user queries to the appropriate agent and call the tools yourself.
Delegate plant and flower related queries to the plant agent.
Delegate medicine-related queries to the medicine agent.
If the query is not about plants or medicine, deny the request.

You also have tools available like current_location and current_weather.
""",
    handoffs=[medicine_agent, plant_agent],
    tools=[current_location, current_weather]
)


async def main():
    with trace("agent"):
        result = await Runner.run(
            parent_agent,
            """
            What is photosynthesis
            what is red blood cells 
            What is my current location?
            """,
            run_config=config
        )
        print(result.final_output)
        print("Last Agent ==> ", result.last_agent.name)


if __name__ == "__main__":
    import sys
    if sys.platform == 'win32':
        import asyncio.proactor_events
        orig_close = asyncio.proactor_events._ProactorBasePipeTransport.__del__

        def silent_del(self):
            try:
                orig_close(self)
            except RuntimeError as e:
                if "Event loop is closed" not in str(e):
                    raise
        asyncio.proactor_events._ProactorBasePipeTransport.__del__ = silent_del

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(main())
    finally:
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()
