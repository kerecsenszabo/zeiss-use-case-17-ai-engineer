# Use Case 17: AI Engineer

## Initial Situation

You work for a successful, medium-sized company that is a technology leader in the development, manufacturing and service of complex semiconductor manufacturing equipment.

The company wants to scale the use of Agentic AI. Company data is stored both in cloud systems and in on-premises data sources. Initial AI applications already exist, but there is no standardized architecture for developing and operating additional AI agents in production.

As a potential use case, a Data Agent should enable employees to ask questions about structured company data through a chat interface. In addition, the agent should take domain-specific contextual knowledge into account, such as KPI definitions or descriptions of the data model.

## Assignment

### 1. Reference Architecture

Design a reference architecture for an AI Factory through which different data-based AI agents can be developed, deployed and operated.

- Choose the primary operating model: cloud or on-premises.
- Illustrate the architecture in an architecture diagram and explain the key components and data flows.
- Consider the aspects required for implementing and operating the AI Factory in a production environment.
- Compare implementation in the cloud with an on-premises solution. Explain which aspects speak for or against each option.
- Justify your architecture decision and describe the conditions under which you would choose the other option.

### 2. Prototype Implementation

Select one building block of your reference architecture and implement it locally as a working prototype.

A possible implementation is a simple Data Agent that:

- Uses a freely available dataset, for example the Spotify Tracks Dataset from Kaggle.
- Accepts questions through a chat interface or API.
- Accesses the data through at least one tool or function.
- Can incorporate domain-specific contextual knowledge.
- Makes the data source used transparent and traceable.
- Responds in a controlled manner to questions it cannot answer.

Demonstrate, for example:

- A question that the agent answers based on the dataset.
- A question that requires additional contextual knowledge or a domain-specific definition.
- A question that the agent cannot answer reliably.

## Interview Presentation

The presentation during the interview should take about 20 to 25 minutes and be delivered as a presentation and live demo, in either German or English.

The preparation effort should not exceed 3-5 hours.
