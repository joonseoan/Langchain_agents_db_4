# [Third tool we provides]
# The general goal is for us to allow our users to ask
# for some query or some question the database, have chatGPT, maybe respond
# with some data in the terminal, but also possibly write that data to an HTML file
# in kind if a table format so that our user could then take that HTML File and maybe share it
# with other people or refer to it themselves later at some point in time.
# We are going to implement two arguments (
# 1. HTML file that it should write to and
# 2. HTML elements to write into the file
# ) at the moment.


# `Tool` for single argument
# `StructuredTool` for multiple arguments
from langchain.tools import Tool, StructuredTool
from pydantic.v1 import BaseModel


def write_report(filename, html):
  with open(filename, 'w') as file:
      # filename: file
      # html: html elements
      file.write(html)


class WriteReportArgsSchema(BaseModel):
   filename: str
   html: str


# why are we using `StructuredTool` instead of `Tool`?
# Tool receives a single argument
# but `StructuredTool` can receive the multiple arguments
write_report_tool = StructuredTool.from_function(
   name="write_report",
   description="Write an HTML file to disk. Use this tool whenever someone asks for a report.",
   func=write_report,
   args_schema=WriteReportArgsSchema,
)

