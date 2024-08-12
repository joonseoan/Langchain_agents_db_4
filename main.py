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
Accepts an `argument` of a sql query as a string, for instance.

To use a tool always respond with the following format:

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

# For multiple `agent_executor`s to ask chaining question
from langchain.memory import ConversationBufferMemory

from dotenv import load_dotenv

# For Tools 
from tools.sql import run_query_tool, list_tables, describe_tables_tool
from tools.report import write_report_tool

# For logs to be used instead of 'verbose=True'
from handlers.chat_model_start_handler import ChatModelStartHandler


load_dotenv()


# For logs - Not beautify
handler = ChatModelStartHandler()


# Using chatting way from ChatGPT (OpenAI) - Beautifying
chat = ChatOpenAI(
  callbacks=[handler]
)


# List up all tables from `db.sqlite`
tables = list_tables()
print('tables: ', tables)  # We should get tuples containing a list of tables


# Using LangChain's ChatPrompt
prompt = ChatPromptTemplate(
  messages=[
    # Since we use `SystemMessage`, we are going to put in table name list.

    # [IMPORTANT] ChatGPT normally has an assumption. For instance, `users` table
    # has all information about user. (Actually, user has foreign key for address)
    # To prevent this assumption, we need to add the command description like "Do not assumption"
    # and to give the function name "describe_tables" that retrieves table information containing columns to be used.
    SystemMessage(content=(
        "You can access to a SQLite database tables. \n"
        f"The database has tables: \n{tables}. \n"
        "Please, do not make any pre assumptions about what tables exist "
        "or what columns exist. Instead, use `describe_tables` function"
      )),
    # For multiple and chaining `agent_executor`.
    # It must be placed here before `HumanMessagePromptTemplate`,
    # to be a kind of building the memory based environment for the next HumanMessage
    # MessagePlaceHolder takes in it input variable and then explode or expand into 
    # a new list of messages
    MessagesPlaceholder(variable_name="chat_history"), 
    
    # "{}" is going to be assumed input variable.
    HumanMessagePromptTemplate.from_template("{input}"),
    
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


# Next week!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!1111


"""
[AgentExecutor]                                 [LangChain]                                                     [ChatGPT]    
                                                /* takes human message */
                                                messages = [                                                      
                                                  {"role": "user", "content": "How many orders are there?"}
                                                ],
input = "How many orders are there?" ---------> functions = [                                          ---------> 
                                                  {
                                                    "name": "execute_a_query",
                                                    "description": "run a sql query",
                                                    "parameters": {
                                                      "type", "object",
                                                      "properties": {
                                                        "query": {
                                                          "type": "string",
                                                        }
                                                      }
                                                    }
                                                  }  
                                                ],



 ***
 The AI Message (no content)
 will be stored "intermediate_steps" in the "intermediate_step_list"
 which is a kind of memory that is 
 set by `agent_scratchpad` in MessagesPlaceholder(variable_name="agent_scratchpad")

 This "intermediate_step_list" is going to store kind of
 bunch of `intermediate step` containing AI messages
 until we get back a final answer, "content" from chatGPT

 ***                                            *** 
                                                  AI Message but it does not have the result content.
 [intermediate_steps]                             It is a AI Message that is "Requesting a function".                     
 AI Message (including Requesting Func)           with "function_call" property.
 Function Message (After run Tool, function call)***
                                                {
                                                  "message": {
                                                    "role": "assistant",
                                                    "function_call": {
                                      <------------   "name": "execute_a_query"                         <-------------
                                                        "arguments": {
                                                          "query": "SELECT COUNT(*) FROM orders"
                                                        }
                                                    }
                                                  }                                                
                                                }                                                  


                                                    messages = [
                                                      HumanMessagePromptTemplate.from_template("{input}"),
                                                      # It was `MessagesPlaceholder(variable_name="agent_scratched")` but in 
                                                      # this agent executor, it is replaced with `AIMessageForFunction` and `FunctionMessage` that was run in 'our app'.
                                                      AIMessageForFunction, (from AI Message requesting function) prev AIMessage with requesting func
                                                      FunctionMessage (Function Message)  : 1500 orders
                                                    ],
After Function Message                ------------> # Functions are sent too



[intermediate_steps]                                                  
 AI Message (Requesting Func)                  
 Function Message (After run Tool)    <------------- {                                                <----------------                       
 AI Message (with Content)
 *** Unfortunately these                                 "message": {
 intermediate_steps are deleted                          "role": "assistant",
 just after receiving the final answer                   # Final AI Message
 AI Message including "content"                          "content": "There are 1500 orders"
 This final AI Message only is saved in memory.                                                       }
 for the next `agent_executor`                       }

Then, we need to use additional memory, `ConversationBufferMemory`.

AI Message (requesting functions) cannot be stored in memory.
However, the first HumanMessage and the final AI Message (with content) are stored in memory.

[memory]
HumanMessagePromptTemplate.from_template("{input}"),
AI Message (with content)

Then we can chaining the questions!!!
"""


# For multiple `agent_executor` questions
memory =ConversationBufferMemory(
  memory_key='chat_history',
  # make sure it returns the memory object
  # It means return or give us back the list of messages
  # as message objects as opposed to a bunch of strings.
  # We would use that list strings if we were using a completion-based language model.
  # We are using ChatGPT here, which is message-based.
  return_messages=True,
)


# We can add different tools.
# `describe_tables_tools` that gives table statement information that has columns.
tools = [
  run_query_tool,
  describe_tables_tool,
  write_report_tool,
]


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
  # Since we use handler, `chat_model_start_handler`
  # we do not need to use verbose=True

  # We can see some output in terminal.
  # verbose=True,
  tools=tools,
  # For the multiple and chaining `agent_executor`
  memory=memory,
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


# 3) Chaining question with memory
# `MessagePlaceholder`set above does not work with `agent`.
agent_executor(
  "How many orders are there? Write the results to an html report."
)


agent_executor(
  "Repeat the exact same process for users and write the results to an html report"
)


# 2) With report
# agent_executor("Please summarize the top 5 most popular products. Write the results to a report file.")


# 1) Basic
# agent_executor("How many users did provide addresses?")