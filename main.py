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

- run_sqlite_query: runs a sqlite query and returns the result.
Accepts an argument of a sql query as a string

to use a tool always respond with the following format:

{
  "name": <name of tool to use>, # typ of db
  "argument": <argument to pass to the tool> # sql query
}

User question: how many open orders do we have?
"""

"""
[Requesting and Responding] - advanced model for chatGPT with JSON schema.

Our App [Requesting]                        
- Sending a list of messages
- Each message has a role (user) and an amount of contents
- Particularly, we are sending the request to chatGPT, it contains a function
  
  messages = [
    {"role": "user", "content":"How many open orders are there?"}
  ],
  
  # GhatGPT will collect this function tool from our app, and then this tool is going to be used to
  # answer the question.

  # BTW, we are not going to build this object manually, instead we will depend upon LangChain.
  # As you can see `Tool` is from LangChain

  tool = Tool.from_function(
    name="execute_a_query",
    description="run a sqlite query",
    func=run_sqlite_query
  )
  
  # Behind this scene, LangChain automatically convert this `tool` above to this kind of function 
  # description objects (Serialized) below.
  # Then, this `tool` serialized definition will be sent to ChatGPT as a part of `User Prompt`
  # or questions. In this file we are using User Prompt below to send this serialized tool to ChatGPT

  functions = [
    # serialized object from `tool` in our app
    {
      "name": "run_sqlite_query",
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
      "name": "run_sqlite_query",
      "arguments": {
        # ChatGPT is sending back the query to our app.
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
        "name": "run_sqlite_query",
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

# `SystemMessage` class allows us to make of plain and simple system message
# that does not use any input variable, and any templates
from langchain.schema import SystemMessage

from langchain.agents import OpenAIFunctionsAgent, AgentExecutor, initialize_agent, AgentType
from dotenv import load_dotenv

# folder.file 
from tools.sql import run_query_tool, list_tables, describe_tables_tool


load_dotenv()


# Using chatting way from ChatGPT (OpenAI)
chat = ChatOpenAI()


tables = list_tables()
print(tables)  # We should get tuples containing a list of tables


# Using LangChain's ChatPrompt
prompt = ChatPromptTemplate(
  messages=[
    # Since we use `SystemMessage`, we are going to put in table name list.

    # [IMPORTANT] ChatGPT normally has an assumption. For instance, `users` table
    # has all information about user. (Actually, user has foreign key for address)
    # To prevent this assumption, we need to add the command description like "Do not assumption"
    # and to give the function name "describe_tables" that retrieves table information to be used.
    SystemMessage(content=(
        "You can access to a SQLite database tables. \n"
        f"The database has tables: \n{tables}."
        "Please, do not make any pre assumptions about what tables exist "
        "or what columns exist. Instead, use `describe_tables` function"
      )),
    # "{}" is going to be assumed input variable.
    HumanMessagePromptTemplate.from_template("{input}"),

    # Next week!!! review HumanMessagePrompt and MessagePlaceHolder ^^^^^^^

    # MessagePlaceHolder takes in it input variable and then explode or expand into 
    # a new list of messages
    
    # It looks for a input variable with the given name, `agent-scratchpad`
    # then it is going to find some data assigned to this variable name,
    # and it is going to explode to some greater number of messages.

    # Its main goal is to keep track of the conversation with ChatGPT
    # We can think of `agent_scratchpad` as a simplified form of memory.

    # We must use `agent_scratchpad` for `agent` using tool
    # Then LangChain <--> ChatGPT can memorize and keep track of conversations.
    
    # """
    #   User's first message
    #   -------------------------
    #   HumanMessage
    #   -------------------------

    #   From user's second message
    #   -------------------------
    #   New HumanMessage
    #   Assistant Message from ChatGPT's first response
    #   Function Message from ChatGPT's first response
    #   -------------------------
    # """
    MessagesPlaceholder(variable_name="agent_scratchpad"),
  ]
)


# We can add different tools.
# `describe_tables_tools` that gives table statement information that has columns.
tools = [run_query_tool, describe_tables_tool]


# `agent` is almost identical with Chain which has input variable, memory, prompts, etc.
# Only different thing is to accept `tools`
# and know how to use `tools` by converting tools (function) to JSON function description
# which ChatGPT expects to receive
agent = OpenAIFunctionsAgent(
  # Target AI (OpenAI ChatGPT)
  llm=chat,
  # LangChain Prompt
  prompt=prompt,
  # Tools for AI (chat GPT)
  tools=tools
)


# 2)
# `agent executor` takes an agent and runs the agent over and over
# until the `response` is not a function call.
# We can simply think it is a fancy while loop.
agent_executor = AgentExecutor(
  agent=agent,
  # We can see some output
  verbose=True,
  tools=tools,
)


# 1) FYI, it is almost identical with what we wrote
# executor = initialize_agent(
#   llm=chat,
#   tools=tools,
#   # It creates default agent type automatically for us
#   # which means we do not need to manually build `agent` above.
#   agent=AgentType.OPENAI_FUNCTIONS,
#   verbose=True,
# )


# [Table setup]
# ChatGPT assumes there is a `User` table automatically.
# agent_executor("How many users are in the database?")

# ChatGPT assuming `addresses` can be in User table but in reality it is not.
# There are many tables containing joint tables and columns.
# We need to provide this info to ChatGPT. 


"""
  [Step One] It is not going to fix a very simple query issue.

  1. Takes ChatGPT's first `query`
  2. Generates `OperationError` no such a column

  It can be run in a query function in our app by using try except in sql.

  def run_sqlite_query(query):
    c = conn.cursor()
  try:
    c.execute(query)
    return c.fetchall()
  except sqlite3.OperationalError as err:
    return f"The following error occurred: {err}"

  3. Send the error to ChatGPT to try again with the different query

  We are going to add `SystemMessage` and an additional `Tool`
  -------------------------------------------------------------------------------------------
  # BTW, we will not send the all schemas. We just need to send all table names to be simple
  # in the `SystemMessage` in the description. (Please, find `SystemMessage` above.)

  SystemMessage:
    You are an AI that can access a sqlite database. The available tables in the database
    are `users`, `orders`, `products`, ....  
  -------------------------------------------------------------------------------------------

  -------------------------------------------------------------------------------------------
  Tools:
    - run_sqlite_query: call with a SQL query to run it (existing tool)

      # This tool is going to allow ChatGPT to provide us with a list table's statement
      # information. We are going to send back table name list that produces its description 
      # of the columns of the tables.
  
    - describe_tables: Call with a list of tables and you will get description
      of what columns that table contains (additional brand new tool)
  -------------------------------------------------------------------------------------------

  4. Take the second query and send the result to ChatGPT.

"""

agent_executor("How many users did provide addresses?")