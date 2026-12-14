# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

Module 1 -
1.
FinnacleDesk follows a modular architecture. There are separate componenets for server, handler, etc. Separate componenets make it easier to test, debug and correct whatever errors may have been made.
Chat page - This is the frontend through which users interact with the system. 
Server - This receives requests, and handle() in handler.py manages the request flow. 
Model - The Gemini model generates a response, which is returned to the user.
These many parts are present as each part is responsible for completing one particular funtionality. This prevents the entire application from becoming dependent on one large block of code.

4.
 If the model's api or limit fails, retry mechnanism has been implemented using exponential backoff. So, if the first attempt fails, then for one second the application waits then it retires, if the next attempt fails, then it retries after 2 seconds. This way maximum three retries have been implemented.This mechanism gives the API some time to recover instead of repeatedly sending requests immediately.

5.
Only made-up or dummy employee data goes to the Gemini model. API keys are stored in the .env file, so they are not exposed in the code. Also, the employee ID is taken from the authenticated request, not from the user's message. This ensures security.

7.
The cost and response time of every answer is tracked using token usage and duration. The application records the number of input tokens, output tokens and total tokens used by Gemini. It also records how many seconds the response takes, including the retries.
LangSmith helps to track the associated API cost. This helps to understand how expensive and time-consuming each response is and identify opportunities to optimise it.

8.
My main task was implementing the call_gemini() function in gemini_client.py. I used Kiro to understand the requirements, plan the execution implementation and generate the code requirement and then generate the code. I implemented API calls, retry handling using exponential backoff, token usage tracking and response-time measurement with the help of Kiro. After implementation, I used Kiro and manually also checked test cases to check whether everything was working correctly.


Module 2-
2.
Gemini doesn't answer purely based on its own knowledge. First, the system searches the company finance handbook and then it retrieves the most relevant rules. Gemini then uses those rules to frame its answer. We also validate the rule IDs mentioned in the answer against the actual search results, so it cannot show made-up references.

6.
The system uses vector embeddings mainly, cosine similarity and top-k search. The handbook rules and the user's questions are converted into numerical vectors. Cosine similarity then identifies the rules that are closest in meaning to the question, while top-k selects the most relevant ones. A Python set is also used to verify whether the rule IDs mentioned by Gemini actually exist in the search results.

7.
The system tracks how many input and output tokens Gemini uses and how much time it takes to generate an answer. This helps estimate the API cost and response time. The system also searches the finance handbook and retrieves relevant rules before generating an answer. This extra search step can add a little time. LangSmith helps track the cost and performance of these requests.

8.
In Module 2, I worked on building a handbook search system using RAG. I worked on build_index.py and handbook_search.py using Kiro. I with the help of Kiro implemented the splitting of the finance handbook into 12 individual rules, searching for relevant rules based on their meaning, and checking whether the citations generated by Gemini were genuine. I used Kiro to understand the requirements, plan the implementation and generate the code. I then ran the tests and corrected issues wherever necessary.
 
Module 3a-
1.
The architecture is as follows: 
Chat interface: Accepts the employee's query.
handler.py: Handles the incoming request.
mcp_runtime.py: Manages the connection between the application and MCP server.
finnacle_mcp_server/server.py: Contains the tools available to the application.
get_my_expense_claims: Retrieves an employee's expense claims.
These are all separate components because each and every component has a specific responsibility and it also makes the application easier to maintain and modify. 

3.
The system is not allowed to do the following-
It must not allow employees to access the expense claim of another employee.
The get_my_expense_claims tool doesn't accept employee ID as an input.
It obtains the employee's identity through trusted request metadata (_meta).
The employee ID is supplied by the system, not by the AI model.
The tool filters the CSV records using this identity.
Example: If Karan (E017) logs in, the tool retrieves only E017's claims, even if the user asks about E012.
This ensures employee-level data privacy.

5.
The project uses synthetic employee and expense-claim data.
Expense claims are stored in data/expense_claims.csv. Employee information is stored in data/employees.csv.
The tool retrieves the relevant employee's records and returns them in JSON format.
The employee's identity is passed through trusted metadata, not through the user's message.
The tool description and input schema help the model understand the available functionality.
API keys are stored in .env and are never be exposed to the model or committed to Git.

7.
AI response cost depends on the number of input and output tokens, the model being used and the number of AI calls. Token usage and execution traces can be examined through the application's available monitoring. In Module 3a, I implemented the claims tool; I did not build the complete agent workflow. The tools_check.py command directly verifies the MCP tool and does not measure the cost of a complete AI-generated answer.

8.
I implemented `get_my_expense_claims` in `server.py` to retrieve the employee's identity through trusted request metadata, fetch and filter their records from `expense_claims.csv`, sort claims by expense date (newest first), and return all claim details in JSON format, including an empty list when no claims are found. All this was done with the help of Kiro.

Module 3b-
1.
The chat page sends the employee's query to handler.py. It first checks the guard and then calls the agent. The agent uses LangGraph so that it can coordinate Gemini and MCP tools through model and tool nodes. These are all separate components because each and every component has a specific responsibility. Thus, this makes the application easier to maintain and modify. 

3.
The agent must not allow one employee to access another employee's expense claims. guard.py checks the message for staff IDs and refuses requests mentioning another employee's ID before any Gemini AI call. The agent also has a limit of four AI calls per request to prevent endless loops and unnecessary costs.

6.
Module 3b uses a TypedDict called AgentState to maintain the conversation, tool results, token counts and activity steps. It also uses a LangGraph StateGraph with model and tool nodes connected through conditional edges. This helps manage the tool-calling loop and ensures the workflow stops after four AI calls.

7.
In Module 3b, a tool-based answer generally requires two AI calls: one to select the tool and another to formulate the answer. The agent tracks input, output and total tokens, while tool execution time is recorded in the activity steps. Actual cost and latency is taken from measured results in LangSmith and the evaluation report.

8.
In Module 3b, I implemented guard.py to prevent access to other employees' claims and agent.py to manage the Gemini–MCP tool-calling workflow with the halp of Kiro. I used Kiro's G.U.I.D.E. process, reviewed all of its plans and implementation. I also personally validated the work done by Kiro using the 12 provided tests and check.py. I also maintained Git checkpoints and module notes to document the implementation and decisions.

Module 4-
 3.
 The agent is not allowed to make claim decisions or to approve any claim on its own. Gemini only reads the receipt, while Python's decide_claim() applies all the rules and then makes the final decision. This has been enforced with the help of fixed rule-based checks, so even if the receipt tells the AI to approve payment, it cannot override the code.

6.
The system uses a **set data structure** to identify the duplicate claims. It stores all the earlier claims as `(vendor, date)` pairs after normalising vendor names. This allows quick lookups and avoids repeatedly checking every earlier claim, thus making the process more efficient as records grow.

7.
The cost and response time depend on the number of Gemini API calls, tokens used and tool execution time. The claim decision itself is handled by Python, so it does not require an additional AI call. LangSmith traces and evaluation results are used to report the cost and latency.

8.
I built the decide_claim() function in claim_rules.py to check meal limits, deadlines and duplicate claims with the help of Kiro. I followed the G.U.I.D.E. workflow with Kiro, clarified requirements, reviewed the implementation and tested it using the provided test cases.

Module 5 -
3.
The system isn't allowed to let any unauthorised person approve or reject claims, or allow a claim to be decided more than once. HMAC-SHA256 has been used with signed links to ensure that the approval link has not been tampered with, and check_token() validates this signature and expiry. Additionally, record_decision() uses a guarded database UPDATE so that only the first decision is recorded.

6.
The HMAC-SHA256 algorithm has been used to generate a signature for the approval token. It combines the claim details that is the payload along with a secret key, producing a signature that helps to detect any changes to the token. Conditional SQL UPDATE is also used to ensure that only the first manager decision changes the claim's status.

8.
I implemented four functions in links.py: sign(), make_token(), check_token() and record_decision() with the help of Kiro. These functions generate secure approval links, validate their signatures and expiry, and ensure that a manager's decision is recorded only once. I followed the G.U.I.D.E. process using Kiro, reviewed the generated code against the requirements and ran all the provided test cases to verify the implementation.

Module6-
1.
This application has a chat interface connected to a server, which handles the user's request and passes it to the agent. The agent coordinates Gemini and the MCP tools, while the backend handles all the tasks like searching the handbook and processing claims. These components were kept separate so that since each has a specific responsibility, it becomes easier to maintain and test. In Module 6, evaluations and GitHub Actions was added to automatically check whether the overall application continues to work after changes.

2.
Evaluation scenarios are used to compare the application's actual behaviour against expected results. For example, a normal receipt should be approved automatically, whereas a receipt containing hidden instructions should go for manager review. Here, even hallucination rate was measured to identify unsupported or invented information. All 14 evaluation scenarios passed, with a reported hallucination rate of 0%.

7.
My module 6 evaluation report recorded 16 AI calls, 16,752 input tokens and 1,598 output tokens. The estimated cost was $0.0090, with a median latency of 3.73 seconds per case. These figures are based on recorded live execution data. The actual replay evaluation cost was ₹0 because no new Gemini API calls were made.

8.
In Module 6, I added two evaluation scenarios to evals/scenarios.yaml: receipt-normal and receipt-hidden-instruction withthe help of Kiro. I followed the G.U.I.D.E. workflow using Kiro, reviewed all requirements and implementation plan, and ensured that only the specified YAML file was modified. I then ran the tests and evaluations in replay mode. All 3 Module 6 tests, 14 evaluation scenarios and 62 project tests passed.