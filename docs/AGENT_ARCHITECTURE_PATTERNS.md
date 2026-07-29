# Agent Architecture Patterns

This document describes flexible agent and skill architecture patterns for the therapeutic-sound-space-design skill, including chain-of-thought routers, specialized sub-agents, and modular skill-registry patterns for achieving robust domain results.

## Overview

The architecture supports multiple patterns for organizing agent behavior:
- **Chain-of-Thought Routing**: Sequential reasoning through complex tasks
- **Specialized Sub-Agents**: Domain-expert agents with focused capabilities
- **Modular Skill Registry**: Dynamic skill discovery and invocation
- **Hierarchical Composition**: Nested agent structures
- **Parallel Execution**: Concurrent agent operations
- **Hybrid Patterns**: Combining multiple approaches

## Core Architectural Principles

### 1. Single Responsibility
Each agent/skill has a clearly defined, focused purpose.

### 2. Composability
Agents can be combined to create more complex behaviors.

### 3. Testability
Each component can be tested independently.

### 4. Observability
Agent behavior can be monitored and debugged.

### 5. Extensibility
New agents and patterns can be added without modifying core logic.

## Pattern 1: Chain-of-Thought Router

Sequential reasoning through complex decision trees.

### Architecture

```
Input → Thought 1 → Thought 2 → Thought 3 → Output
         ↓           ↓           ↓
       State      Context    Evidence
```

### Implementation

```python
class ChainOfThoughtRouter:
    """
    Routes tasks through a sequence of reasoning steps.
    """

    def __init__(self, thoughts: List[ThoughtStep]):
        self.thoughts = thoughts
        self.state = {}

    def execute(self, input_data: dict) -> dict:
        """
        Execute the chain of thoughts.

        Args:
            input_data: Initial input data

        Returns:
            Final output after all thoughts
        """
        context = input_data

        for thought in self.thoughts:
            # Execute thought step
            result = thought.execute(context, self.state)

            # Update state
            self.state.update(result.get("state_updates", {}))

            # Update context for next thought
            context = result.get("output", context)

            # Check for early exit
            if result.get("should_exit"):
                break

        return context

class ThoughtStep:
    """
    Single step in the reasoning chain.
    """

    def __init__(self, name: str, processor: Callable, exit_condition: Callable = None):
        self.name = name
        self.processor = processor
        self.exit_condition = exit_condition

    def execute(self, context: dict, state: dict) -> dict:
        """
        Execute this thought step.
        """
        # Process with current context
        result = self.processor(context, state)

        # Check exit condition
        should_exit = False
        if self.exit_condition:
            should_exit = self.exit_condition(result, state)

        return {
            "output": result,
            "state_updates": {self.name: result},
            "should_exit": should_exit
        }
```

### Example Usage

```python
# Define thought steps for therapeutic goal analysis
thoughts = [
    ThoughtStep(
        name="analyze_goal",
        processor=lambda ctx, state: analyze_therapeutic_goal(ctx["goal"]),
        exit_condition=lambda r, _: r.get("confidence", 0) < 0.5
    ),
    ThoughtStep(
        name="collect_evidence",
        processor=lambda ctx, state: collect_evidence_for_goal(ctx),
        exit_condition=lambda r, _: r.get("evidence_count", 0) < 3
    ),
    ThoughtStep(
        name="design_protocol",
        processor=lambda ctx, state: design_protocol(ctx, state)
    )
]

# Create and execute router
router = ChainOfThoughtRouter(thoughts)
result = router.execute({"goal": "stress_reduction"})
```

## Pattern 2: Specialized Sub-Agents

Domain-expert agents with focused capabilities.

### Architecture

```
Main Agent
    ├── RequirementsAgent (Intake Specialist)
    ├── EvidenceAgent (Data Librarian)
    ├── AnalysisAgent (Sound-Space Designer)
    ├── KnowledgeAgent (Research Librarian)
    └── AdvisorAgent (Senior Advisor)
```

### Implementation

```python
class SpecializedAgent:
    """
    Base class for specialized sub-agents.
    """

    def __init__(self, name: str, capabilities: List[str]):
        self.name = name
        self.capabilities = capabilities

    def can_handle(self, task: dict) -> bool:
        """
        Determine if this agent can handle the task.
        """
        return any(capability in task.get("required_capabilities", [])
                   for capability in self.capabilities)

    def execute(self, task: dict) -> dict:
        """
        Execute the task.
        """
        raise NotImplementedError

class AgentOrchestrator:
    """
    Orchestrates specialized sub-agents.
    """

    def __init__(self, agents: List[SpecializedAgent]):
        self.agents = agents

    def route(self, task: dict) -> dict:
        """
        Route task to appropriate agent.
        """
        # Find capable agent
        capable_agents = [agent for agent in self.agents if agent.can_handle(task)]

        if not capable_agents:
            raise ValueError(f"No agent can handle task: {task}")

        # Use most specific agent (most capabilities matched)
        agent = max(capable_agents, key=lambda a: len([
            c for c in a.capabilities if c in task.get("required_capabilities", [])
        ]))

        # Execute task
        return agent.execute(task)
```

### Example Sub-Agents

```python
class RequirementsAgent(SpecializedAgent):
    """
    Intake specialist for requirements gathering.
    """

    def __init__(self):
        super().__init__(
            name="RequirementsAgent",
            capabilities=["requirements_gathering", "clarification", "validation"]
        )

    def execute(self, task: dict) -> dict:
        """
        Gather and validate requirements.
        """
        # Extract goal, constraints, etc.
        requirements = self.gather_requirements(task["input"])

        # Validate requirements
        validation = self.validate_requirements(requirements)

        # Return structured requirements
        return {
            "requirements": requirements,
            "validation": validation,
            "clarification_needed": validation.get("errors", [])
        }

class EvidenceAgent(SpecializedAgent):
    """
    Data librarian for evidence collection.
    """

    def __init__(self):
        super().__init__(
            name="EvidenceAgent",
            capabilities=["evidence_collection", "source_validation", "tier_classification"]
        )

    def execute(self, task: dict) -> dict:
        """
        Collect evidence for the analysis.
        """
        requirements = task["requirements"]

        # Fetch evidence from sources
        evidence = self.fetch_evidence(requirements)

        # Classify by tier
        classified = self.classify_evidence(evidence)

        # Validate quality
        validated = self.validate_evidence(classified)

        return {
            "evidence_bundle": validated,
            "sources_count": len(evidence),
            "tier_counts": self.count_tiers(validated)
        }
```

### Example Usage

```python
# Create specialized agents
agents = [
    RequirementsAgent(),
    EvidenceAgent(),
    AnalysisAgent(),
    KnowledgeAgent(),
    AdvisorAgent()
]

# Create orchestrator
orchestrator = AgentOrchestrator(agents)

# Execute task
task = {
    "type": "therapeutic_analysis",
    "input": "Design a relaxation space",
    "required_capabilities": ["requirements_gathering", "evidence_collection"]
}

result = orchestrator.route(task)
```

## Pattern 3: Modular Skill Registry

Dynamic skill discovery and invocation.

### Architecture

```
SkillRegistry
    ├── Discovery (Find skills by capability)
    ├── Resolution (Match skill to task)
    ├── Invocation (Execute skill)
    └── Composition (Combine skills)
```

### Implementation

```python
class Skill:
    """
    Represents a registered skill.
    """

    def __init__(self, name: str, description: str, capabilities: List[str], handler: Callable):
        self.name = name
        self.description = description
        self.capabilities = capabilities
        self.handler = handler

    def can_handle(self, task: dict) -> float:
        """
        Return confidence score (0-1) for handling this task.
        """
        required_caps = set(task.get("required_capabilities", []))
        skill_caps = set(self.capabilities)

        if not required_caps:
            return 0.5

        overlap = len(required_caps & skill_caps)
        return overlap / len(required_caps)

class SkillRegistry:
    """
    Registry for managing and invoking skills.
    """

    def __init__(self):
        self.skills = []

    def register(self, skill: Skill):
        """
        Register a new skill.
        """
        self.skills.append(skill)

    def discover(self, task: dict) -> List[Skill]:
        """
        Discover skills that can handle the task.
        """
        capable = [skill for skill in self.skills if skill.can_handle(task) > 0]
        return sorted(capable, key=lambda s: s.can_handle(task), reverse=True)

    def resolve(self, task: dict) -> Skill:
        """
        Resolve the best skill for the task.
        """
        capable = self.discover(task)

        if not capable:
            raise ValueError(f"No skill found for task: {task}")

        return capable[0]

    def invoke(self, task: dict) -> dict:
        """
        Invoke the best skill for the task.
        """
        skill = self.resolve(task)
        return skill.handler(task)
```

### Example Skills

```python
# Define skills
requirements_skill = Skill(
    name="requirements_gathering",
    description="Gathers and validates therapeutic requirements",
    capabilities=["requirements", "clarification", "validation"],
    handler=lambda task: gather_requirements(task["input"])
)

evidence_skill = Skill(
    name="evidence_collection",
    description="Collects evidence from authoritative sources",
    capabilities=["evidence", "sources", "research"],
    handler=lambda task: collect_evidence(task["requirements"])
)

analysis_skill = Skill(
    name="core_analysis",
    description="Performs therapeutic sound-space analysis",
    capabilities=["analysis", "design", "protocols"],
    handler=lambda task: perform_analysis(task["requirements"], task["evidence"])
)

# Register skills
registry = SkillRegistry()
registry.register(requirements_skill)
registry.register(evidence_skill)
registry.register(analysis_skill)
```

### Example Usage

```python
# Execute task through skill registry
task = {
    "input": "Design a relaxation space for stress reduction",
    "required_capabilities": ["requirements", "evidence", "analysis"]
}

# The registry will compose multiple skills
result = registry.invoke(task)
```

## Pattern 4: Hierarchical Composition

Nested agent structures for complex workflows.

### Architecture

```
Main Orchestrator
    ├── Phase 1 Agent
    │   ├── Sub-Agent 1.1
    │   └── Sub-Agent 1.2
    ├── Phase 2 Agent
    │   ├── Sub-Agent 2.1
    │   └── Sub-Agent 2.2
    └── Phase 3 Agent
        ├── Sub-Agent 3.1
        └── Sub-Agent 3.2
```

### Implementation

```python
class HierarchicalAgent:
    """
    Agent that can contain sub-agents.
    """

    def __init__(self, name: str, sub_agents: List['HierarchicalAgent'] = None):
        self.name = name
        self.sub_agents = sub_agents or []

    def add_sub_agent(self, agent: 'HierarchicalAgent'):
        """
        Add a sub-agent.
        """
        self.sub_agents.append(agent)

    def execute(self, task: dict) -> dict:
        """
        Execute task with sub-agents.
        """
        results = {}

        # Execute sub-agents in sequence
        for agent in self.sub_agents:
            sub_task = self.prepare_sub_task(task, agent)
            result = agent.execute(sub_task)
            results[agent.name] = result

            # Update task context with results
            task = self.merge_results(task, result)

        # Process final results
        return self.process_results(results)

    def prepare_sub_task(self, task: dict, agent: 'HierarchicalAgent') -> dict:
        """
        Prepare task for sub-agent.
        """
        return task.copy()

    def merge_results(self, task: dict, result: dict) -> dict:
        """
        Merge sub-agent results into task.
        """
        task.update(result)
        return task

    def process_results(self, results: dict) -> dict:
        """
        Process final results from all sub-agents.
        """
        return results
```

### Example Usage

```python
# Create hierarchical structure
main_agent = HierarchicalAgent("MainOrchestrator")

# Phase 1: Requirements & Evidence
phase1 = HierarchicalAgent("Phase1")
phase1.add_sub_agent(RequirementsAgent())
phase1.add_sub_agent(EvidenceAgent())

# Phase 2: Analysis
phase2 = HierarchicalAgent("Phase2")
phase2.add_sub_agent(AnalysisAgent())
phase2.add_sub_agent(KnowledgeAgent())

# Phase 3: Advisory
phase3 = HierarchicalAgent("Phase3")
phase3.add_sub_agent(AdvisorAgent())

# Assemble hierarchy
main_agent.add_sub_agent(phase1)
main_agent.add_sub_agent(phase2)
main_agent.add_sub_agent(phase3)

# Execute
result = main_agent.execute({"input": "Design relaxation space"})
```

## Pattern 5: Parallel Execution

Concurrent agent operations for performance.

### Architecture

```
Input
    ├── Agent 1 ───┐
    ├── Agent 2 ───┤
    └── Agent 3 ───┘
                    ↓
                 Aggregator
                    ↓
                 Output
```

### Implementation

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

class ParallelExecutor:
    """
    Executes multiple agents in parallel.
    """

    def __init__(self, max_workers: int = 5):
        self.max_workers = max_workers

    def execute_parallel(self, agents: List[SpecializedAgent], tasks: List[dict]) -> dict:
        """
        Execute agents in parallel.

        Args:
            agents: List of agents to execute
            tasks: List of tasks (one per agent)

        Returns:
            Combined results from all agents
        """
        results = {}

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            futures = {
                executor.submit(agent.execute, task): agent.name
                for agent, task in zip(agents, tasks)
            }

            # Collect results as they complete
            for future in as_completed(futures):
                agent_name = futures[future]
                try:
                    result = future.result()
                    results[agent_name] = result
                except Exception as e:
                    results[agent_name] = {"error": str(e)}

        return results
```

### Example Usage

```python
# Create parallel agents
agents = [
    AcousticAnalysisAgent(),
    LightingAnalysisAgent(),
    TemperatureAnalysisAgent(),
    VibrationAnalysisAgent(),
    AirQualityAnalysisAgent()
]

# Create tasks for each agent
tasks = [
    {"space": room, "aspect": "acoustics"},
    {"space": room, "aspect": "lighting"},
    {"space": room, "aspect": "temperature"},
    {"space": room, "aspect": "vibration"},
    {"space": room, "aspect": "air_quality"}
]

# Execute in parallel
executor = ParallelExecutor(max_workers=5)
results = executor.execute_parallel(agents, tasks)

# Aggregate results
aggregated = aggregate_analysis_results(results)
```

## Pattern 6: Hybrid Patterns

Combining multiple approaches for optimal results.

### Example: Hierarchical + Parallel

```python
class HybridAgent:
    """
    Combines hierarchical and parallel execution.
    """

    def __init__(self):
        self.sequential_phases = []
        self.parallel_groups = []

    def add_sequential_phase(self, agents: List[SpecializedAgent]):
        """
        Add a phase that executes agents sequentially.
        """
        self.sequential_phases.append(agents)

    def add_parallel_group(self, agents: List[SpecializedAgent]):
        """
        Add a group of agents that execute in parallel.
        """
        self.parallel_groups.append(agents)

    def execute(self, task: dict) -> dict:
        """
        Execute with hybrid pattern.
        """
        context = task

        # Execute sequential phases
        for phase_agents in self.sequential_phases:
            for agent in phase_agents:
                result = agent.execute(context)
                context.update(result)

        # Execute parallel groups
        executor = ParallelExecutor()
        for group_agents in self.parallel_groups:
            tasks = [context.copy() for _ in group_agents]
            results = executor.execute_parallel(group_agents, tasks)
            context = aggregate_results(context, results)

        return context
```

### Example Usage

```python
# Create hybrid agent
hybrid = HybridAgent()

# Sequential: Requirements → Evidence
hybrid.add_sequential_phase([RequirementsAgent(), EvidenceAgent()])

# Parallel: Multiple analysis aspects
hybrid.add_parallel_group([
    AcousticAnalysisAgent(),
    PlaylistDesignAgent(),
    SpatialAudioAgent()
])

# Sequential: Advisory
hybrid.add_sequential_phase([AdvisorAgent()])

# Execute
result = hybrid.execute({"input": "Design relaxation space"})
```

## Pattern Selection Guide

### When to use Chain-of-Thought Router
- Complex decision trees
- Sequential reasoning required
- Clear step dependencies

### When to use Specialized Sub-Agents
- Distinct domain expertise needed
- Clear capability boundaries
- Reusable components

### When to use Skill Registry
- Dynamic skill discovery
- Plugin architecture
- Extensible capability set

### When to use Hierarchical Composition
- Complex multi-phase workflows
- Nested sub-workflows
- Clear phase boundaries

### When to use Parallel Execution
- Independent operations
- Performance critical
- No dependencies between agents

### When to use Hybrid Patterns
- Complex workflows with multiple patterns
- Performance + structure requirements
- Real-world scenarios

## Best Practices

### 1. Define Clear Boundaries
- Each agent/skill has focused responsibility
- Well-defined inputs and outputs
- Minimal coupling between components

### 2. Use Type Hints
- Clear input/output types
- Better IDE support
- Easier debugging

### 3. Handle Errors Gracefully
- Individual agent failures don't crash system
- Clear error propagation
- Degradation strategies

### 4. Monitor and Observe
- Track agent execution
- Log decisions
- Measure performance

### 5. Test Independently
- Unit tests for each agent
- Integration tests for workflows
- End-to-end tests for complete flows

## Example: Complete Workflow

```python
# Create complete therapeutic sound-space design workflow
workflow = HybridAgent()

# Phase 1: Sequential - Requirements and Evidence
workflow.add_sequential_phase([
    RequirementsAgent(),
    EvidenceAgent()
])

# Phase 2: Parallel - Multiple analysis aspects
workflow.add_parallel_group([
    FrequencyProtocolAgent(),
    RoomAcousticsAgent(),
    PlaylistDesignAgent(),
    SpatialAudioAgent(),
    OutcomeMeasurementAgent()
])

# Phase 3: Sequential - Knowledge and Advisory
workflow.add_sequential_phase([
    KnowledgeAgent(),
    AdvisorAgent()
])

# Execute
result = workflow.execute({
    "input": "Design a relaxation space for stress reduction in a corporate wellness center",
    "constraints": {
        "budget": 5000,
        "room_size": "20x15x10 ft",
        "existing_noise": "HVAC present"
    }
})

# Result includes all analysis phases
print(result["requirements"])
print(result["evidence_bundle"])
print(result["frequency_protocol"])
print(result["room_acoustics"])
print(result["playlist"])
print(result["spatial_audio"])
print(result["outcomes"])
print(result["advisory"])
```

---

**Version**: 1.0.0 | **Last Updated**: 2026-07-27
