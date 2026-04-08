# Jig Agents

## Requirements

An "Agent" in this projects definition is defined by:
    * The Model it will use
    * The role it is given via the system prompt
    * The context it is given
    * What tools it has access to
    * What files it has access to
    * What skills it has installed
    * What plugins it has installed
    * What MCPs it has available
    
Some Examples of Agents are:
    * Product Owner
    * Developer
    * Tester
    * QA
    * Project Manager

Every Agent needs to be able to:
    * Communicate with other agents – Both to initiate and response to requests for chat
    * Signal that it has completed the task
    * Signal that it has failed the task with reasons why
    * Use the Jig MCP server to get information about the Project/Issue, etc
    * Store "memories" of things that worked and things that didn't
    * A persistent conversation memory per project and possibly globally
    






### Competent as Coding Tasks