import base64
import json
import logging
import os
from github import Github
from typing_extensions import override
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events.event_queue import EventQueue
from a2a.types import (
    TaskArtifactUpdateEvent,
    TaskState,
    TaskStatus,
    TaskStatusUpdateEvent,
)
from a2a.utils import new_task, new_text_artifact

from testronaut_dependencies.app.graph.agent import graph
from testronaut_dependencies.app.graph.nodes import GetPRDiff
from testronaut_dependencies.app.graph.types import GraphDeps, GraphState

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

logger = logging.getLogger(__name__)


class DependencyAgentExector(AgentExecutor):
    """Currency AgentExecutor Example."""

    def __init__(self):
        self.agent = graph

    @override
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        _ = context.get_user_input()
        task = context.current_task

        if not context.message:
            raise Exception("No message provided")

        if not task:
            task = new_task(context.message)
            event_queue.enqueue_event(task)

        gh = Github(GITHUB_TOKEN)
        deps = GraphDeps(
            gh=gh,
            repo_name="VoteX",
            owner_name="soorya-u",
            pr_number=75,
            commit_sha="b783535",
        )

        graph_res = await graph.run(
            start_node=GetPRDiff(), deps=deps, state=GraphState()
        )

        event_queue.enqueue_event(
            TaskArtifactUpdateEvent(
                append=False,
                contextId=task.contextId,
                taskId=task.id,
                lastChunk=True,
                artifact=new_text_artifact(
                    name="current_result",
                    description="Result of request to agent.",
                    text=json.dumps(
                        {
                            k: base64.b64decode(v).decode("utf-8")
                            for k, v in graph_res.output.items()
                        }
                    ),
                ),
            )
        )
        event_queue.enqueue_event(
            TaskStatusUpdateEvent(
                status=TaskStatus(state=TaskState.completed),
                final=True,
                contextId=task.contextId,
                taskId=task.id,
            )
        )

    @override
    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise Exception("cancel not supported")
