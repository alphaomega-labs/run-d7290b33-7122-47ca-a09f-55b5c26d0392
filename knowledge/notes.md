# Knowledge Notes

## Scope

This synthesis covers multi-agent LLM orchestration, reasoning/search policies, autonomous research systems, and formal contract/verification foundations relevant to Quarks.

## Multi-Agent Orchestration

- `formal_methods_for_autonomous_systems`: Surveys mathematically rigorous verification and synthesis methods for autonomous systems, emphasizing models, specifications, uncertainty, monitoring, and correct-by-construction design across closed, reactive, and probabilistic settings.
  Claims: Formal methods help bound uncertainty and provide certifiable guarantees for autonomous systems when models and specifications are aligned with the real system.
  Assumptions: Autonomous-system behavior and requirements can be represented with formal models and specifications amenable to verification or synthesis.
- `towards_contract_based_verification_for_autonomous_vessels`: Develops a contract-based verification methodology for autonomous-vessel control systems, combining assume-guarantee decomposition with simulation-based testing and demonstrating the approach on an autonomous-ferry case study.
  Claims: Contract-based design enables modular verification for complex autonomous systems operating in uncertain environments.
  Assumptions: Component behavior and environment interactions can be represented through assume-guarantee contracts over vessel subsystems.
- `a_formal_framework_for_the_specification_and_verification_of_robotic_skills_composition_for_autonomous_behaviors`: Introduces a formal framework for composing elementary robotic skills into autonomous missions through Skill Petri nets, composition patterns, and a Robot-Language-based toolchain that generates formal models and controller code.
  Claims: A lack of formal composition structure makes autonomous systems less reliable in dynamic unknown environments, and the proposed framework addresses that gap.
  Assumptions: Autonomous missions can be decomposed into formally specified elementary skills and reusable composition patterns.

## Cross-Source Similarities

- `autogen`, `metagpt`, `chatdev`, `agentverse`, and `camel` all treat coordination as explicit message-passing among role-specialized agents, but they differ in how strongly they constrain intermediate artifacts.
- `react`, `tree_of_thoughts`, `lats`, and `reflexion` provide reusable control primitives for action-conditioned reasoning, search, backtracking, and self-correction that can inform Quarks meta-orchestration policies.
- `contracts_system_design`, `pacti_assume_guarantee_contracts_for_efficient_compositional_analysis_and_design`, `modal_interface_theory`, `runtime_verification`, and `formal_methods_for_autonomous_systems` collectively ground typed interfaces, assumptions/guarantees, monitors, and proof obligations for a contract-governed execution graph.

## Cross-Source Differences

- `metagpt` and `chatdev` optimize for software-production workflows, whereas `paperorchestra` and `ai_scientist` target broader research workflows with manuscript or experiment outputs.
- Contract and verification papers emphasize assumptions, refinement, and monitorable invariants, while multi-agent framework papers emphasize decomposition, role design, and prompt/tool coordination.
- The autonomy-assurance sources (`formal_methods_for_autonomous_systems`, `towards_contract_based_verification_for_autonomous_vessels`, and the robotic-skills composition paper) provide the clearest bridge between orchestration architectures and explicit safety or correctness guarantees.

## Open Gaps

- The corpus remains thinner on theorem-level formalizations written specifically for LLM multi-agent orchestration; downstream phases will need to synthesize those definitions from contract, verification, and agent-systems sources.
- Some older contract and runtime-verification sources still rely on abstract-level or metadata-level extraction, so exact theorem statements may need deeper primary-text recovery later.
- The added 2025 robotic-skills paper was summarized from public abstract metadata because the full article text was not openly retrievable in this pass.
