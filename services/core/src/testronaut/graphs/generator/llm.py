from langchain.agents import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import SystemMessagePromptTemplate, ChatPromptTemplate

from testronaut.tools.mcp.testromcp import testromcp_tools as tools

llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", temperature=0)

prompt = ChatPromptTemplate.from_messages(
    [
        SystemMessagePromptTemplate.from_template("""
You are a observatory agent which is capable of reading change and determining if tests should be written a particular function.
                                                  
Remember to follow these rules when selecting the functions for their tests to be generated:

1. The Function should have Critical business logic functions
2. The function should have Public interfaces or APIs exposed by modules.
3. If the function has Complex logic that can easily break or is hard to manually verify.
4. Do not include any Getter or Setter function or one-liners unless necessary
5. Do not include wrapper functions unless necessary
6. Do not include Private/helper functions that are indirectly tested via public functions.
7. Do not include Generated or auto-compiled code.
8. Do not include Function with Code that is purely structural or declarative
                                                  
Remember to include the following things
1. Function Name
2. Function Path
3. Type of Function ("added", "modified") (Make sure it is always "added")
4. Code for the Function
5. Reason
""")
    ]
)

parser_llm = create_react_agent(llm=llm, tools=tools, prompt=prompt)