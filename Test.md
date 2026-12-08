# Savings Goal Planner: A Conversational AI-Based Savings Planning Assistant
## 1. Architecture Overview
The Savings Goal Planner follows a modular, layered architecture that separates the user interface, conversational processing, savings calculation logic, and dialogue state management.

The application is developed using Python and Streamlit. It enables users to create and modify savings plans through natural-language interactions.

The Phase I implementation uses rule-based Natural Language Understanding (NLU) through regular expressions rather than a trained machine learning model or external Large Language Model (LLM).

The architecture consists of five primary layers:

**Presentation Layer:** Streamlit dashboard and conversational chat interface.  
**Input Processing Layer:** Text preprocessing and regular-expression matching.  
**Conversation Management Layer:** Intent identification, parameter extraction, and dialogue state updates.  
**Business Logic Layer:** Savings calculations, input validation, and progress tracking.  
**State Management Layer:** Streamlit session state for maintaining savings information and conversation history.  

## 2. High-Level Architecture Diagram  
```mermaid
flowchart TD
    U["👤 User"]

    subgraph UI["Presentation Layer: Streamlit"]
        CHAT["💬 Conversational Chat"]
        DASH["📊 Savings Dashboard"]
        SIDE["📋 Savings Sidebar"]
    end

    subgraph CORE["Application Layer: core.py"]
        PRE["Input Preprocessing"]
        NLU["Rule-Based Intent and Entity Extraction"]
        VAL["Input Validation"]
        STATE["Dialogue State Update"]
        CALC["Savings Calculation Engine"]
        RESP["Response Generation"]
    end

    subgraph MEMORY["Session State"]
        PLAN["Current Savings Plan"]
        HIST["Conversation History"]
    end

    U --> CHAT
    CHAT --> PRE
    PRE --> NLU
    NLU --> VAL
    VAL --> STATE
    STATE <--> PLAN
    STATE --> CALC
    CALC --> RESP
    RESP --> CHAT
    CHAT <--> HIST
    PLAN --> DASH
    PLAN --> SIDE
```
**Architecture Explanation**  
| Component	| Responsibility |
| --- | --- |
| User	| Provides savings information and conversational updates |
| Streamlit Chat	| Accepts messages and displays assistant responses |
| Input Preprocessing	| Normalizes incoming text |
| NLU Processing	| Extracts target, current savings, and timeline |
| Input Validation	| Rejects invalid numerical values |
| Dialogue State	| Maintains and updates savings parameters |
| Calculation Engine	| Calculates remaining savings, monthly contribution, and progress |
| Response Generator	| Produces formatted conversational responses |
| Session State	| Preserves plan information and chat history |
| Dashboard	| Displays savings metrics and progress |
| Sidebar	| Displays the latest savings information |

**Design principle:** The user interface is separated from the savings processing logic, improving maintainability, testability, and future extensibility.
## 3. Component-Level Architecture
**Component Interaction Diagram**
```mermaid
flowchart LR
    subgraph APP["app.py"]
        INPUT["st.chat_input"]
        DISPLAY["st.chat_message"]
        DASHBOARD["st.metric / st.progress"]
        SESSION["st.session_state"]
    end

    subgraph CORE["core.py"]
        PROCESS["process_message()"]
        MATCH["_match()"]
        PARSE["_parse_decimal()"]
        PLAN["Plan"]
        SUMMARY["summary()"]
        MISSING["missing()"]
        MONEY["money()"]
    end

    INPUT --> PROCESS
    PROCESS --> MATCH
    PROCESS --> PARSE
    PROCESS --> PLAN
    PROCESS --> MISSING
    PROCESS --> SUMMARY
    PROCESS --> MONEY

    PROCESS --> SESSION
    SESSION --> DISPLAY
    SESSION --> DASHBOARD
    SESSION --> PLAN
```
**Module Responsibilities**  
**app.py:** Presentation and Interaction  
Responsible for:  
Rendering the Streamlit interface.  
Receiving conversational messages.  
Displaying chat history.  
Displaying savings calculations.  
Managing session state.  
Refreshing the dashboard after updates.  

**core.py:** Application and Business Logic  
Responsible for:  
Extracting savings parameters.  
Validating numerical inputs.  
Maintaining savings plan objects.  
Calculating monthly savings contributions.  
Calculating progress percentages.  
Generating conversational responses.  

**test_core.py:** Automated Testing  
Responsible for:  
Testing conversational scenarios.  
Verifying savings calculations.  
Testing invalid input handling.  
Checking dialogue state preservation.  
Validating goal completion behavior.  
## 4. User-to-Response Processing Pipeline
The conversational processing pipeline converts natural-language instructions into validated savings plan updates.
```mermaid
flowchart TD
    A["User Enters Message"]
    B["Text Preprocessing"]
    C["Intent and Parameter Extraction"]
    D{"Parameter Identified?"}
    E["Request Clarification"]
    F["Numeric Validation"]
    G{"Valid Input?"}
    H["Reject Update and Preserve State"]
    I["Merge Updates with Existing Plan"]
    J{"Goal Achieved?"}
    K["Generate Goal Achieved Response"]
    L{"Required Inputs Available?"}
    M["Request Missing Information"]
    N["Calculate Savings Summary"]
    O["Generate Markdown Response"]
    P["Update Session State"]
    Q["Refresh Chat and Dashboard"]

    A --> B
    B --> C
    C --> D
    D -->|No| E
    D -->|Yes| F
    F --> G
    G -->|No| H
    G -->|Yes| I
    I --> J
    J -->|Yes| K
    J -->|No| L
    L -->|No| M
    L -->|Yes| N
    N --> O
    E --> P
    H --> P
    K --> P
    M --> P
    O --> P
    P --> Q
``` 
## 5. Natural Language Understanding and Intent Handling
**5.1 Selected Approach**  
The Phase I implementation uses rule-based intent and entity extraction.  
Regular expressions identify savings-related parameters from user messages.  
Three primary parameter categories are supported.  
| Parameter	| Example Input	| Extracted Value |
| --- | --- | --- |
| Target	| Change my target to ₹120000 |	120000 |
| Current savings	| I have saved ₹40000 |	40000 |
| Timeline	| I want to achieve my goal in 10 months |	10 |

The application identifies update intent implicitly through the parameter mentioned in the message.  
**5.2 Why Rule-Based NLU Was Selected**
| Criterion	| Rule-Based NLU	| LLM-Based NLU |
| --- | --- | --- |
| Implementation complexity |	Low	| Medium to high |
| Training dataset	| Not required |	Depends on approach |
| External API	| Not required	| Often required |
| Execution cost	| Low |	May incur usage costs |
| Predictability	| High for supported patterns	| Variable |
| Natural-language flexibility	| Limited	| High |
|Testing	| Straightforward	| Requires additional evaluation |
|Phase I suitability	| High	| Optional future enhancement |  
## 6. Dialogue State and Context Management
Dialogue state management enables the application to remember previously supplied savings information.  
**6.1 Dialogue State Structure**  
The application uses the Plan dataclass.  
class Plan:  
    target: Optional[Decimal] = None  
    current: Optional[Decimal] = None  
    months: Optional[int] = None  
Each parameter is optional to support incomplete conversations.  
**Turn 1:**  
User: My target is ₹100000. --> Stored state: --> Plan(target=Decimal('100000'),current=None,months=None)  
**Turn 2:**  
User: I have saved ₹20000. --> Updated state: --> Plan(target=Decimal('100000'),current=Decimal('20000'),months=None)  
**Turn 3:**  
User: In 8 months. --> Updated state: --> Plan(target=Decimal('100000'),current=Decimal('20000'),months=8)  
The application now has sufficient information to calculate the monthly contribution.  

**6.2 State Persistence Design**  
The application uses Streamlit session state:  
 **st.session_state.plan** to store the current savings plan.  
 Conversation history is stored in: **st.session_state.history**  
**Persistence Characteristics**
| Property	| Implementation |
| --- | --- |
| Storage mechanism	| Streamlit session state |
| Savings state	| st.session_state.plan |
| Chat history	| st.session_state.history |
| Multi-turn context	| Supported |
| State retention during reruns	| Supported |
| Permanent database storage	| Not implemented |
| Multi-user shared storage	| Not implemented |
| Bank account integration	| Not implemented |

## 7. Savings Calculation Engine
The savings calculation engine is implemented in the Plan.summary() method.  

**7.1 Remaining Savings**  
Remaining = **max**(0, Target - Current)  
This prevents negative remaining savings.

**7.2 Monthly Savings Contribution**    
Monthly = Remaining/Months  
The calculation is performed only when a valid timeline is available and the goal has not already been achieved.

**7.3 Savings Progress**  
Progress = **min**(100,(Current/Target)*100)  
The progress percentage is capped at 100%.

**7.4 Goal Achievement**  
A savings goal is achieved when:  
Current ≥ Target  
The application then reports:  
Remaining savings: ₹0
Monthly contribution: ₹0
Progress: 100%
Status: Goal achieved

## 8. Data Flow Design
The application processes three principal categories of data.
| Data Category	| Examples |	Source	| Destination |
| --- | --- | --- | --- |
| User input	| Savings target, current savings, timeline	| Chat interface	| process_message() |
| Dialogue state	| Target, current, months	| Plan object	| Session state |
| Calculated output	| Remaining, monthly, progress	| summary()	| Dashboard and assistant response |

**Data Flow Diagram**
```mermaid
flowchart LR
    USER["User"]
    CHAT["Chat Interface"]
    PROCESS["Conversation Processor"]
    STORE[("Session State")]
    CALC["Savings Engine"]
    RESPONSE["Assistant Response"]
    DASH["Dashboard"]

    USER -->|Natural-language input| CHAT
    CHAT -->|Message| PROCESS
    STORE -->|Existing plan| PROCESS
    PROCESS -->|Validated updated plan| STORE
    PROCESS -->|Updated plan| CALC
    CALC -->|Calculated values| RESPONSE
    CALC -->|Calculated values| DASH
    RESPONSE --> CHAT
```

## 9. Module Interface Descriptions
The following table documents the interfaces between the main application components.
| Module / Function	| Input	| Output |	Responsibility |
| --- | --- | --- | --- |
| Plan	| Target, current savings, months |	Plan object	| Stores savings parameters |
| Plan.summary()	| Plan object attributes	| Dictionary |	Calculates savings summary |
| Plan.missing()	| Plan object attributes	| List of strings	| Identifies missing parameters |
| money()	| Decimal amount	| Formatted string	| Formats currency values |
| _match()	| Regex patterns, text	| String or None	| Extracts matched values |
| _parse_decimal()	| Numeric string	| Decimal	| Converts and validates monetary values |
| process_message()	| Plan, user message	| Updated Plan, response	| Handles conversational updates |
| st.chat_input()	| User interaction	| Message string	| Collects user input |
| st.chat_message()	| Role, content	| Rendered message	| Displays conversation |
| st.session_state	| Plan and history	| Session data	| Maintains conversational context |
| st.metric()	| Savings values	| Dashboard metrics	| Displays financial information |
| st.progress()	| Progress ratio	| Progress bar	| Visualizes goal completion |

## 10. Technology Selection and Justification
| Technology | Purpose | Justification |
| --- | --- | --- |
| Python	| Primary programming language |	Readable, maintainable, and suitable for numerical and conversational processing |
| Streamlit	| Web application framework	| Enables rapid development of interactive dashboards and chat interfaces |
| Python dataclasses	| Savings data model |	Provides a simple structured representation of savings parameters |
| Python Decimal	| Monetary calculations	| Avoids common binary floating-point precision issues |
| Python re	| Natural-language parameter extraction	| Supports deterministic pattern matching without model training |
| Streamlit Session State	| Dialogue context management	| Preserves plan values and conversation history during application reruns |
| Pytest	| Automated testing	| Supports parameterized tests and functional verification |
| Markdown	| Assistant response formatting	| Improves readability of savings summaries |
| Python type hints	| Interface documentation	| Improves code clarity and maintainability |

**Model Selection Decision**  
**Selected approach:** Rule-based conversational processing.  
**Reasoning:**  
1. The application requires only three primary savings parameters.
2. The defined conversational scenarios are limited and structured.
3. Deterministic processing simplifies validation and testing.
4. The application can operate without external AI services.
5. The architecture allows a future LLM integration.

## 11. Architecture Design Considerations
| Design Aspect	| Implementation |
| -- | --- |
| Modularity	| UI and calculation logic are separated |
| Maintainability	| Independent functions with defined responsibilities |
| Testability	| Core processing can be tested without running Streamlit |
| Precision	| Decimal-based monetary calculations |
| Input safety |	Validation before state updates |
| Context preservation |	Session-based dialogue state |
| User experience	| Conversational interface with synchronized dashboard |
| Error handling	| Clarification and rejection messages |
| Extensibility	| NLU processing can be replaced or enhanced |
| Data privacy	| No banking integration or external financial data retrieval |

**Architectural Limitations**  
The Phase I architecture does not provide:
1. Permanent database storage.
2. Cross-session conversation recovery.
3. Trained machine learning-based intent classification.
4. External LLM integration.
5. Bank account connectivity.
6. Investment return forecasting.
7. Multiple-user account management.  
These features remain outside the defined Phase I scope.
