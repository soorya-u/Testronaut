from pydantic import BaseModel, Field
from pydantic_ai import Agent


class AgentOutput(BaseModel):
    """Returns the Internal Depedency files paths for a given file"""

    files: list[str] = Field(
        description="List of File Paths which the given file depends on."
    )


def get_deps_agent():
    return Agent(
        "google-gla:gemini-2.0-flash",
        output_type=AgentOutput,
        system_prompt=(
            "You are an Agent which finds the dependencies of the file, given the file content."
            "Make sure you only give the internal dependencies, not the external one."
            "Make sure that the file path should start from the root, so that the content of these dependencies can be fetched from Github in the Future."
            "Below is an example structure as to how inputs are provided and how the output should be provided. Note that the example is in Typescript, but the upcoming request can be in any language."
            """
            Input: 
                File: src/app/page.tsx
                Content: 
                ```
                import { cn } from "@/lib/utils";
                import { Button } from "@/components/ui/button";

                export default function HomePage() {
                    ....
                }
                ```
            """
            "Output: ['src/lib/utils.ts', 'src/components/ui/button.tsx']"
        ),
    )
