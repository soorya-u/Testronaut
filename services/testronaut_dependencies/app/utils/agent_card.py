from a2a.types import (
    AgentAuthentication,
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)


def get_agent_card(host: str, port: int):
    """Returns the Agent Card for the Currency Agent."""

    capabilities = AgentCapabilities(streaming=False, pushNotifications=False)

    skill = AgentSkill(
        id="convert_currency",
        name="Currency Exchange Rates Tool",
        description="Helps with exchange values between various currencies",
        tags=["currency conversion", "currency exchange"],
        examples=["What is exchange rate between USD and GBP?"],
        inputModes=["json", "application/json"],
        outputModes=["json", "application/json"],
    )

    return AgentCard(
        name="Currency Agent",
        description="Helps with exchange rates for currencies",
        url=f"http://{host}:{port}/",
        version="1.0.0",
        defaultInputModes=["json", "application/json"],
        defaultOutputModes=["json", "application/json"],
        capabilities=capabilities,
        skills=[skill],
        authentication=AgentAuthentication(schemes=["public"]),
    )
