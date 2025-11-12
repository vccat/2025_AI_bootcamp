import asyncio
import sys
import wikipagent
from agent_logging import log_run, save_log

agent = wikipagent.create_agent()
agent_callback = wikipagent.NamedCallback(agent)

async def run_agent(user_prompt: str):

    results = await agent.run(
        user_prompt=user_prompt,
        event_stream_handler=agent_callback
    )

    log_entry = log_run(agent, results)
    log_path = save_log(log_entry)
    print(f"Log saved to: {log_path}")

    return results


def main():
    # Read from command line
    if len(sys.argv) < 2:
        print("Usage: python main.py '<your question here>'")
        sys.exit(1)

    user_prompt = sys.argv[1]
    result = asyncio.run(run_agent(user_prompt))

    print("\n=== Final Answer ===")
    print(result.output)


if __name__ == '__main__':
    main()




