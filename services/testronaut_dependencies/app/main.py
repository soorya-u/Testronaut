import logging
import sys
import click
import uvicorn
import os

from dotenv import load_dotenv
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore

from testronaut_dependencies.app.utils.agent_card import get_agent_card
from testronaut_dependencies.app.graph.exector import DependencyAgentExector

load_dotenv()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


@click.command()
@click.option("--host", "host", default="localhost")
@click.option("--port", "port", default=10000)
def main(host: str, port: int):
    if not os.getenv("GEMINI_API_KEY"):
        print("GEMINI_API_KEY environment variable not set.")
        sys.exit(1)

    print(os.getenv("GEMINI_API_KEY"))

    request_handler = DefaultRequestHandler(
        agent_executor=DependencyAgentExector(),
        task_store=InMemoryTaskStore(),
    )

    server = A2AStarletteApplication(
        agent_card=get_agent_card(host, port), http_handler=request_handler
    )

    uvicorn.run(server.build(), host=host, port=port)


if __name__ == "__main__":
    main()
