from __future__ import annotations

import base64
import logging

from dataclasses import dataclass
from github.Repository import Repository
from pydantic_graph import BaseNode, End, GraphRunContext

from testronaut_dependencies.app.graph.types import GraphDeps, GraphState
from testronaut_dependencies.app.graph.model import get_deps_agent
from testronaut_dependencies.app.constants.file_types import (
    REJECTED_FILES_FOR_PROCESSING,
)

logger = logging.getLogger(__name__)


@dataclass
class GetPRDiff(BaseNode[GraphState, GraphDeps]):
    async def run(self, ctx: GraphRunContext[GraphState, GraphDeps]) -> GetFileContent:
        logger.info(f"Fetching Repository {ctx.deps.owner_name}/{ctx.deps.repo_name}")
        repo = ctx.deps.gh.get_repo(f"{ctx.deps.owner_name}/{ctx.deps.repo_name}")

        logger.info(f"Fetching Pull Request {ctx.deps.pr_number}")
        pr = repo.get_pull(ctx.deps.pr_number)

        diff_files = pr.get_files()

        logger.info(
            f"Fetched Diff Files: {[file.filename for file in diff_files if file.filename.split('.')[-1] not in REJECTED_FILES_FOR_PROCESSING]}"
        )

        for file in diff_files:
            if file.filename.split(".")[-1] not in REJECTED_FILES_FOR_PROCESSING:
                ctx.state.stack.add(file.filename)

        return GetFileContent(repo=repo)


@dataclass
class GetFileContent(BaseNode[GraphState, GraphDeps, dict[str, str]]):
    repo: Repository

    async def run(
        self, ctx: GraphRunContext[GraphState, GraphDeps]
    ) -> GetDependencyThroughLLM | GetFileContent | End[dict[str, str]]:
        if len(ctx.state.stack) == 0:
            logger.info(f"Stack Empty")
            return End(ctx.state.results)

        file = ctx.state.stack.pop()
        logger.info(f"Popped File: {file}")

        if file in ctx.state.results:
            logger.info(f"File content of {file} exists")
            return GetFileContent(repo=self.repo)

        file_contents = self.repo.get_contents(path=file, ref=ctx.deps.commit_sha)

        if isinstance(file_contents, list):
            file_contents = file_contents[0]

        # logger.info(
        #     f"Fetched File Content: {base64.b64decode(file_contents.content).decode('utf-8')}"
        # )

        logger.info(f"Fetched File Content saved in State")
        ctx.state.results[file] = file_contents.content

        return GetDependencyThroughLLM(
            repo=self.repo, file_path=file, file_content=file_contents.content
        )


@dataclass
class GetDependencyThroughLLM(BaseNode[GraphState, GraphDeps]):
    repo: Repository
    file_path: str
    file_content: str

    async def run(self, ctx: GraphRunContext[GraphState, GraphDeps]) -> GetFileContent:
        logger.info("Running Agent")
        result = await get_deps_agent().run(
            f"""
            File: {self.file_path}
            Content: 
            ```
            {base64.b64decode(self.file_content).decode("utf-8")}
            ```
            """,
        )

        logger.info(f"Response from Agent: {result.output.files}")

        files = result.output.files

        for file in files:
            ctx.state.stack.add(file)

        return GetFileContent(repo=self.repo)
