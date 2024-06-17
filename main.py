"""
How to access to SQL (DB)
from the language model like ChatGPT.

We can test chatGPT in `platform.openai.com/playground`

**** Please find the diagram ***** attached to find out
how the ChatGPT and our app use DB.

First, what we need to do is that
when ChatGPT does not have any idea for the user question,
we need to make it use tool. Then ChatGPT request the tool like SQL to our app.
Then our app executes the SQL and receives the result. And finally ChatGPT have enough information
to answer the question.

In other words, the app is to make ChatGPT have the DB environment instead of context like pdf and text file.
"""

"""
[Prompt] - The text based request (as described below) works for all AI models.
However, sometimes it does respond with incorrect JSON format particularly in ChatGPT.
Therefore, for ChatGPT, it developed the advanced model with JSON schema. 

You have access to following tools:

- run_query: runs a sqlite query and returns the result.
Accepts an argument of a sql query as a string

to use a tool always respond with the following format:

{
  "name": <name of tool to use>,
  "argument": <argument to pass to the tool>
}

How many open orders do we have?
"""

"""
[Requesting and Responding] - advanced model for chatGPT with JSON schema.

Our App [Requesting]                        
- Sending a list of messages
- Each message has a role and an amount
  of contents
- Particularly, we are sending the request
  to chatGPT, it contains a function

  
  messages = [
    {"role": "user", "content":"How many open orders are there?"}
  ],
  
  # GhatGPT will collect this function tool from out app, and then this tool is going to be used to
  # answer the question.

  # BTW, we are not going to build this object manually, instead we will depend upon LangChain.
  # As you can see `Tool` is from LangChain

  tool = Tool.from_function(
    name="execute_a_query",
    description="run a sqlite query",
    func=run_query
  )
  
  # Behind this scene, LangChain automatically convert this `tool` above to this kind of function 
  # description objects (Serialized) below.
  # Then, this `tool` serialized definition will be sent to ChatGPT as a part of `User Prompt`
  # or questions. In this file we are using User Prompt below to send this serialized tool to ChatGPT

  {
      "name": "execute_a_query",
      "description": "Run a sql query",
      "parameter" : {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
        },
      },
    },
  },

  functions = [
    # serialized object from `tool` in our app
    {
      "name": "run_query",
      "description": "Run a sql query. Returns the result",
      "parameter" : {         ----------->      These arguments are described using JSON schema (transform.tools/json-to-json-schema)
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "the sql query to execute (actual sql query)",
          },
        },
      },
    },
    # We can add other functions if we want to do so.
  ]

ChatGPT [Responding]

{
  "message": {
    "role": "assistant",
    "function_call: {
      "name": "run_query",
      "arguments": {
        # We will use this query in our app function.
        "query": "SELECT COUNT(*) FROM orders'"
      }
    }
  }
}

Our App will have the answer  
  messages = [
    {"role": "user", "content":"How many open orders are there?"},
    {
      "role": "assistant",
      "function_call": {
        "name": "run_query",
        "arguments": {
          "query": "SELECT COUNT(*) FROM orders;"
        }
      }
    },
    {
      "role": "function",
      "content": "93",
    }
  ]
"""

from langchain.chat_models import ChatOpenAI
from langchain.prompts import (
  ChatPromptTemplate,
  HumanMessagePromptTemplate,
  MessagesPlaceholder,
)
from langchain.agents import OpenAIFunctionsAgent, AgentExecutor
from dotenv import load_dotenv
from tools.sql import run_query_tool

load_dotenv()
chat = ChatOpenAI()

prompt = ChatPromptTemplate(
  messages=[
    # "{}" is going to be assumed input variable.
    HumanMessagePromptTemplate.from_template("{input}"),
    # Next week!!! review Human MessagePrompt and MessagePlaceHolder ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    # taking in it input variable and then explode or expand into a new list of messages
    MessagesPlaceholder(variable_name="agent_scratchpad")
  ]
)

tools = [run_query_tool]

agent = OpenAIFunctionsAgent(
  llm=chat,
  prompt=prompt,
  tools=tools
)

agent_executor = AgentExecutor(
  agent=agent,
  # We can see some output
  verbose=True,
  tools=tools,
)

agent_executor("How many users are in the database?")